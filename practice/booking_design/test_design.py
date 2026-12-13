import json
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from booking import Model
from calculations import capacity, cache_loss, desired_pods, pool_budget, traffic, worked_results


class ArithmeticTests(unittest.TestCase):
    def test_traffic(self):
        expected = [(2000000,'23.15','231.48'),(20000,'.23','2.31'),(12000,'.14','1.39'),(32000,'.37','3.70')]
        for daily, average, peak in expected:
            self.assertEqual([f'{x:.2f}' for x in traffic(daily)],
                             [f'{D(average):.2f}',f'{D(peak):.2f}'])

    def test_capacity_scenarios(self):
        self.assertEqual(capacity(), {'average': (D('11.5'),1,D('6.50')),
                                      'peak': (52,2,36), 'growth': (520,20,360)})

    def test_hit_sensitivity_only_changes_origin(self):
        for hit, origin in [('.50',46),('.75',36),('.90',30)]:
            self.assertEqual(capacity(hit)['peak'], (52,2,origin))

    def test_browse_peak_sensitivity(self):
        result = capacity(browse_peak_factor=6)
        self.assertEqual(result['average'][0], D('11.5'))
        self.assertEqual(result['peak'], (72,2,41))
        self.assertEqual(result['growth'][2],410)

    def test_cache_failure(self):
        result = cache_loss()
        self.assertEqual(result['totals'],[200,440,1280])
        self.assertEqual((result['admitted'],result['shed']),(350,850))
        self.assertEqual(cache_loss(cost=2)['admitted'],175)

    def test_overcommitted_cache_budget(self):
        result = cache_loss(protected=600)
        self.assertEqual(result['admitted'],0)
        self.assertTrue(result['reserved_over_capacity'])

    def test_pods_and_connections(self):
        self.assertEqual([desired_pods(x) for x in (0,120,300,480,1000)], [5,5,13,20,20])
        self.assertEqual(pool_budget(),(80,80,True))
        self.assertEqual(pool_budget(surge=3),(88,80,False))

    def test_bad_inputs(self):
        for hit in ('-.1','1.1','NaN','Infinity'):
            with self.assertRaises(ValueError):
                capacity(hit)
        for call in (lambda: traffic(-1), lambda: cache_loss(cost=0),
                     lambda: desired_pods(10,target=0),lambda: desired_pods(-1),
                     lambda: pool_budget(surge=-1)):
            with self.assertRaises(ValueError):
                call()

    def test_checked_expected_output(self):
        self.assertEqual(worked_results(),json.loads(Path(__file__).with_name('expected-results.json').read_text()))


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.model = Model()
        self.model.initialize()
        self.addCleanup(self.model.close)

    def hold(self, customer='Ada', now=0):
        status, hold = self.model.acquire(customer,'S42',now)
        self.assertEqual(status,201)
        return hold

    def pending(self):
        hold = self.hold()
        status, booking = self.model.confirm('Ada',hold,'key-1',1)
        self.assertEqual(status,202)
        return hold, booking

    def test_stale_display_never_allocates(self):
        self.hold()
        self.assertEqual(self.model.acquire('Ben','S42',2),(409,'SLOT_UNAVAILABLE'))
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM claims').fetchone(),(1,))

    def test_missing_and_unauthenticated(self):
        self.assertEqual(self.model.acquire('', 'S42',0)[0],401)
        self.assertEqual(self.model.acquire('Ada','missing',0)[0],404)

    def test_authorize_before_replay(self):
        hold, booking = self.pending()
        self.assertEqual(self.model.confirm('Ben',hold,'key-1',2),(404,'NOT_FOUND'))
        self.assertEqual(self.model.confirm('',hold,'key-1',2)[0],401)
        self.assertEqual(self.model.confirm('Ada',hold,'',2)[0],400)

    def test_duplicate_keys_and_distinct_intentions(self):
        hold, booking = self.pending()
        self.assertEqual(self.model.confirm('Ada',hold,'key-1',2),(202,booking))
        self.assertEqual(self.model.confirm('Ada',hold,'key-2',2),(202,booking))
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM bookings').fetchone(),(1,))
        self.model.db.execute("INSERT INTO slots VALUES ('S43')")
        _, other = self.model.acquire('Ada','S43',3)
        self.assertEqual(self.model.confirm('Ada',other,'key-1',4),(409,'IDEMPOTENCY_KEY_REUSED'))

    def test_deadline_is_exclusive_even_without_cleanup(self):
        hold = self.hold()
        self.assertEqual(self.model.confirm('Ada',hold,'at-deadline',300),(409,'HOLD_EXPIRED'))
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM bookings').fetchone(),(0,))
        self.assertEqual(self.model.acquire('Ben','S42',300)[0],201)

    def test_success_before_expiry_and_duplicate_callback(self):
        hold, booking = self.pending()
        self.assertEqual(self.model.payment_success(booking,299),'CONFIRMED')
        self.assertEqual(self.model.payment_success(booking,301),'CONFIRMED')
        self.assertEqual(len(self.model.pending_events()),1)
        self.assertEqual(self.model.acquire('Ben','S42',1000)[0],409)
        # The recorded acceptance does not pretend to be a current status read.
        self.assertEqual(self.model.confirm('Ada',hold,'key-1',1000),(202,booking))

    def test_unknown_payment_preserved(self):
        _, booking = self.pending()
        self.assertEqual(self.model.db.execute('SELECT state,payment,refund FROM bookings WHERE id=?',(booking,)).fetchone(),
                         ('PENDING','UNKNOWN','NONE'))
        self.assertEqual(self.model.pending_events(),[])

    def test_success_at_deadline_requires_refund(self):
        _, booking = self.pending()
        self.assertEqual(self.model.payment_success(booking,300),'REFUND_REQUIRED')
        self.assertEqual(self.model.pending_events(),[])
        self.assertEqual(self.model.acquire('Ben','S42',300)[0],201)

    def test_late_payment_cannot_displace_new_owner(self):
        _, booking = self.pending()
        ben = self.hold('Ben',301)
        self.assertEqual(self.model.payment_success(booking,302),'REFUND_REQUIRED')
        self.assertEqual(self.model.payment_success(booking,303),'REFUND_REQUIRED')
        self.assertEqual(self.model.db.execute('SELECT hold FROM claims').fetchone(),(ben,))
        self.assertEqual(self.model.db.execute('SELECT state,payment,refund FROM bookings WHERE id=?',(booking,)).fetchone(),
                         ('EXPIRED','SUCCEEDED','REQUIRED'))

    def test_producer_rollback_is_atomic(self):
        _, booking = self.pending()
        # Fail AFTER state changes but before outbox insertion can succeed.
        self.model.db.execute("CREATE TRIGGER reject_event BEFORE INSERT ON outbox BEGIN SELECT RAISE(ABORT,'injected'); END")
        with self.assertRaises(Exception) as caught:
            self.model.payment_success(booking,2)
        self.assertIn('injected',str(caught.exception))
        self.assertEqual(self.model.db.execute('SELECT state,payment FROM bookings').fetchone(),('PENDING','UNKNOWN'))
        self.assertEqual(self.model.db.execute('SELECT state FROM holds').fetchone(),('HELD',))
        self.assertEqual(self.model.pending_events(),[])

    def test_outbox_retry_identity_and_consumer_crashes(self):
        _, booking = self.pending()
        self.model.payment_success(booking,2)
        event = self.model.pending_events()[0]
        # Acceptance unknown / mark lost: pending identity remains identical.
        self.assertEqual(self.model.pending_events(),[event])
        with self.assertRaisesRegex(RuntimeError,'injected'):
            self.model.consume(*event,fail_before_commit=True)
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM processed').fetchone(),(0,))
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM notifications').fetchone(),(0,))
        self.assertTrue(self.model.consume(*event))
        # Lost ack following committed consumer effect: redelivery is harmless.
        self.assertFalse(self.model.consume(*event))
        self.assertTrue(self.model.consume('another-occurrence-id',booking))
        self.assertEqual(self.model.db.execute('SELECT count(*) FROM notifications').fetchone(),(1,))
        self.model.broker_accepted(event[0])
        self.assertEqual(self.model.pending_events(),[])

    def test_durable_restart_recovers_original_outcome(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory)/'lab.sqlite')
            model = Model(path)
            try:
                model.initialize()
                _, hold = model.acquire('Ada','S42',0)
                original = model.confirm('Ada',hold,'key',1)
            finally:
                model.close()
            model = Model(path)
            try:
                self.assertEqual(model.confirm('Ada',hold,'key',2),original)
                model.payment_success(original[1],3)
                self.assertEqual(model.pending_events(),[(f'confirmed:{original[1]}',original[1])])
            finally:
                model.close()

    def test_two_connections_race_one_slot(self):
        with TemporaryDirectory() as directory:
            path = str(Path(directory)/'race.sqlite')
            init = Model(path)
            init.initialize()
            init.close()
            barrier = Barrier(2)
            def attempt(customer):
                model = Model(path)
                try:
                    barrier.wait(timeout=3)
                    return model.acquire(customer,'S42',0)
                finally:
                    model.close()
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(attempt, ('Ada','Ben')))
            self.assertEqual(sorted(status for status,_ in results),[201,409])
            verify = Model(path)
            try:
                self.assertEqual(verify.db.execute('SELECT count(*) FROM claims').fetchone(),(1,))
                self.assertEqual(verify.db.execute('SELECT count(*) FROM holds').fetchone(),(1,))
            finally:
                verify.close()


if __name__ == '__main__':
    unittest.main()
