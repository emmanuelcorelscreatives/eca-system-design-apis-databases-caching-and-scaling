"""Offline transaction model, not an HTTP/payment/broker implementation.

SQLite BEGIN IMMEDIATE serializes writers in this isolated lab. Logical integer
seconds stand in for the authoritative database clock. Never pass client time
into a real allocation decision. No external operations occur in transactions.
"""
import json
import sqlite3
from contextlib import contextmanager

SCHEMA = '''
CREATE TABLE slots(id TEXT PRIMARY KEY);
CREATE TABLE holds(
 id INTEGER PRIMARY KEY, slot TEXT NOT NULL REFERENCES slots(id),
 customer TEXT NOT NULL, deadline INTEGER NOT NULL,
 state TEXT NOT NULL CHECK(state IN ('HELD','EXPIRED','CONFIRMED')));
CREATE TABLE claims(
 slot TEXT PRIMARY KEY REFERENCES slots(id),
 hold INTEGER UNIQUE NOT NULL REFERENCES holds(id));
CREATE TABLE bookings(
 id INTEGER PRIMARY KEY, hold INTEGER UNIQUE NOT NULL REFERENCES holds(id),
 state TEXT NOT NULL CHECK(state IN ('PENDING','CONFIRMED','EXPIRED')),
 payment TEXT NOT NULL CHECK(payment IN ('UNKNOWN','SUCCEEDED')),
 refund TEXT NOT NULL DEFAULT 'NONE');
CREATE TABLE requests(
 customer TEXT NOT NULL, operation TEXT NOT NULL, key TEXT NOT NULL,
 hold INTEGER NOT NULL REFERENCES holds(id), result TEXT NOT NULL,
 PRIMARY KEY(customer,operation,key));
CREATE TABLE outbox(
 event TEXT PRIMARY KEY, booking INTEGER UNIQUE NOT NULL REFERENCES bookings(id),
 published INTEGER NOT NULL DEFAULT 0);
CREATE TABLE processed(consumer TEXT, event TEXT, PRIMARY KEY(consumer,event));
CREATE TABLE notifications(booking INTEGER PRIMARY KEY REFERENCES bookings(id));
'''


class Model:
    def __init__(self, path=':memory:'):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=2)
        self.db.execute('PRAGMA foreign_keys=ON')

    def close(self):
        self.db.close()

    def initialize(self):
        # Only initialize a fresh database. No destructive reset or DROP logic.
        self.db.executescript(SCHEMA)
        self.db.execute("INSERT INTO slots VALUES ('S42')")

    @contextmanager
    def transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def expire(self, slot, now):
        """Caller holds the write transaction; keep historical records."""
        row = self.db.execute('SELECT h.id,h.deadline,h.state FROM claims c '
                              'JOIN holds h ON h.id=c.hold WHERE c.slot=?', (slot,)).fetchone()
        if row and row[2] == 'HELD' and now >= row[1]:
            self.db.execute("UPDATE holds SET state='EXPIRED' WHERE id=?", (row[0],))
            self.db.execute("UPDATE bookings SET state='EXPIRED' WHERE hold=? AND state='PENDING'", (row[0],))
            self.db.execute('DELETE FROM claims WHERE slot=?', (slot,))

    def acquire(self, customer, slot, now):
        if not customer:
            return 401, 'UNAUTHENTICATED'
        with self.transaction():
            if not self.db.execute('SELECT 1 FROM slots WHERE id=?', (slot,)).fetchone():
                return 404, 'NOT_FOUND'
            self.expire(slot, now)
            if self.db.execute('SELECT 1 FROM claims WHERE slot=?', (slot,)).fetchone():
                return 409, 'SLOT_UNAVAILABLE'
            hold = self.db.execute("INSERT INTO holds(slot,customer,deadline,state) VALUES (?,?,?,'HELD')",
                                   (slot, customer, now+300)).lastrowid
            self.db.execute('INSERT INTO claims VALUES (?,?)', (slot, hold))
            return 201, hold

    def confirm(self, customer, hold, key, now):
        """Start ONE simulated payment attempt; timeout means PENDING, not failure.

        Same-key replay returns the original accepted logical response, not the
        current booking status. Booking UNIQUE(hold) also protects different keys.
        """
        if not customer:
            return 401, 'UNAUTHENTICATED'
        if not isinstance(key, str) or not key.strip():
            return 400, 'INVALID_KEY'
        with self.transaction():
            row = self.db.execute('SELECT slot,customer,deadline,state FROM holds WHERE id=?', (hold,)).fetchone()
            if not row or row[1] != customer:
                return 404, 'NOT_FOUND'
            scope = (customer, 'confirm', key)
            prior = self.db.execute('SELECT hold,result FROM requests WHERE customer=? AND operation=? AND key=?', scope).fetchone()
            if prior:
                return tuple(json.loads(prior[1])) if prior[0] == hold else (409, 'IDEMPOTENCY_KEY_REUSED')
            self.expire(row[0], now)
            existing = self.db.execute('SELECT id FROM bookings WHERE hold=?', (hold,)).fetchone()
            if existing:
                result = (202, existing[0])
            elif now >= row[2] or row[3] != 'HELD':
                result = (409, 'HOLD_EXPIRED')
            else:
                booking = self.db.execute("INSERT INTO bookings(hold,state,payment) VALUES (?,'PENDING','UNKNOWN')", (hold,)).lastrowid
                result = (202, booking)
            self.db.execute('INSERT INTO requests VALUES (?,?,?,?,?)', (*scope, hold, json.dumps(result)))
            return result

    def payment_success(self, booking, now):
        """Input represents already VERIFIED, matching provider success.

        Authentication, amount/currency checks and provider reconciliation are
        prerequisites outside this model, NOT implemented by this function.
        """
        with self.transaction():
            row = self.db.execute('SELECT h.id,h.slot,h.deadline,b.state FROM bookings b '
                                  'JOIN holds h ON h.id=b.hold WHERE b.id=?', (booking,)).fetchone()
            if row is None:
                raise ValueError('unknown booking')
            if row[3] == 'CONFIRMED':
                return 'CONFIRMED'
            self.expire(row[1], now)
            owner = self.db.execute('SELECT hold FROM claims WHERE slot=?', (row[1],)).fetchone()
            if owner == (row[0],) and now < row[2]:
                self.db.execute("UPDATE holds SET state='CONFIRMED' WHERE id=?", (row[0],))
                self.db.execute("UPDATE bookings SET state='CONFIRMED',payment='SUCCEEDED' WHERE id=?", (booking,))
                self.db.execute('INSERT INTO outbox(event,booking) VALUES (?,?)', (f'confirmed:{booking}', booking))
                return 'CONFIRMED'
            self.db.execute("UPDATE bookings SET state='EXPIRED',payment='SUCCEEDED',refund='REQUIRED' WHERE id=?", (booking,))
            return 'REFUND_REQUIRED'

    def pending_events(self):
        return self.db.execute('SELECT event,booking FROM outbox WHERE published=0 ORDER BY event').fetchall()

    def broker_accepted(self, event):
        """Call ONLY after simulated acceptance. Unknown keeps event pending."""
        self.db.execute('UPDATE outbox SET published=1 WHERE event=?', (event,))

    def consume(self, event, booking, fail_before_commit=False):
        """Trusted fixture input, atomic local inbox effect. No external email."""
        with self.transaction():
            inserted = self.db.execute("INSERT INTO processed VALUES ('inbox-v1',?) ON CONFLICT DO NOTHING", (event,)).rowcount
            if inserted:
                self.db.execute('INSERT INTO notifications VALUES (?) ON CONFLICT DO NOTHING', (booking,))
            if fail_before_commit:
                raise RuntimeError('injected crash before consumer commit')
        # A broker acknowledgement belongs here, after the commit.
        return bool(inserted)
