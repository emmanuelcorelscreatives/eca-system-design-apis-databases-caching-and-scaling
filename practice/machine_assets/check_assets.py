"""Offline validation only. Requires Python 3.10+ and installed PyYAML."""
import ast
import hashlib
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from datetime import datetime
from decimal import Decimal
import re
import unittest

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def practice(lesson):
    folder, = REPO.glob(f'modules/*/lessons/{lesson:02}-*/practice')
    return folder


def yaml_file(lesson, name):
    return yaml.safe_load((practice(lesson)/name).read_text())


def samples(expression):
    """Only the value+increment×repeat notation used by this fixture."""
    values = []
    for term in expression.split():
        value, step, repetitions = re.fullmatch(r'(\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)x(\d+)', term).groups()
        values.extend(Decimal(value)+Decimal(step)*i for i in range(int(repetitions)+1))
    return values


def firing_minutes(ratio, attempts):
    """Arithmetic only, for consecutive, equally spaced one-minute samples."""
    since = None
    firing = []
    for t, (r, a) in enumerate(zip(samples(ratio), samples(attempts), strict=True)):
        since = (t if since is None else since) if r > Decimal('.05') and a >= 100 else None
        if since is not None and t-since >= 5:
            firing.append(t)
    return firing


def valid_event(event):
    """Lesson fixture policy, not a broker schema or a general RFC validator."""
    def nonblank(value):
        return isinstance(value, str) and bool(value.strip())

    if not isinstance(event, dict) or event.get('eventType') != 'booking.confirmed.v1':
        return False
    data = event.get('data')
    if not isinstance(data, dict) or not all(nonblank(v) for v in (
        event.get('eventId'), event.get('correlationId'), data.get('bookingId')
    )):
        return False
    stamp = event.get('occurredAt')
    if not isinstance(stamp, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', stamp):
        return False
    try:
        datetime.fromisoformat(stamp.replace('Z','+00:00'))
    except ValueError:
        return False
    return True


class Assets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edge = json.loads((HERE/'edge-cases.json').read_text())

    def test_l39_source_route_and_state_contract(self):
        fixture = self.edge['l39']
        app = ast.parse((practice(39)/'app.py').read_text())
        funcs = {node.name: node for node in app.body if isinstance(node, ast.FunctionDef)}
        routes = {name: [deco.func.attr, deco.args[0].value]
                  for name, fn in funcs.items() for deco in fn.decorator_list
                  if isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute)
                  and isinstance(deco.func.value, ast.Name) and deco.func.value.id == 'app'}
        self.assertEqual(routes, fixture['routes'])

        def calls(name):
            return [node for node in ast.walk(funcs[name]) if isinstance(node, ast.Call)]

        def receiver_calls(name, receiver, method):
            return [call for call in calls(name) if isinstance(call.func, ast.Attribute)
                    and isinstance(call.func.value, ast.Name) and call.func.value.id == receiver
                    and call.func.attr == method]

        redis_write, = receiver_calls('server_start', 'store', 'set')
        self.assertEqual(ast.literal_eval(redis_write.args[1]), fixture['identity'])
        self.assertEqual({kw.arg: ast.literal_eval(kw.value) for kw in redis_write.keywords},
                         {'ex': fixture['redisTtlSeconds']})
        self.assertEqual(len(receiver_calls('server_who', 'store', 'get')), 1)
        self.assertEqual(len(receiver_calls('server_end', 'store', 'delete')), 1)
        self.assertEqual(len(receiver_calls('signed_end', 'session', 'clear')), 1)
        self.assertFalse(receiver_calls('signed_end', 'store', 'delete'))
        with closing(sqlite3.connect(':memory:')) as conn:
            conn.executescript((practice(39)/'init.sql').read_text())
            self.assertEqual(conn.execute('SELECT * FROM bookings').fetchall(),
                             [tuple(fixture['postgresSeed'])])

    def test_l44_event_input_variants(self):
        event = json.loads((practice(44)/'booking.confirmed.v1.json').read_text())
        for case in self.edge['l44']:
            with self.subTest(case=case['name']):
                candidate = {**event, **case.get('set', {})}
                for key in case.get('remove', []):
                    del candidate[key]
                self.assertEqual(valid_event(candidate), case['expectedValid'])

    def test_l57_threshold_variants(self):
        for case in self.edge['l57']:
            with self.subTest(case=case['name']):
                self.assertEqual(firing_minutes(case['ratio'], case['attempts']), case['firingMinutes'])

    def test_extraction_manifest(self):
        manifest = json.loads((HERE/'extraction-manifest.json').read_text())
        self.assertEqual(len(manifest['entries']),9)
        for entry in manifest['entries']:
            source, asset = (REPO/entry[name] for name in ('source','asset'))
            for kind, path in [('source',source),('asset',asset)]:
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),entry[kind+'Sha256'])
            if entry['mode'] == 'wrapper stripped':
                payload = source.read_text().split('\n\n',1)[1].rsplit('\nVerified course plan date:',1)[0]
                self.assertEqual(asset.read_text().rstrip('\n'),payload.rstrip('\n'))

    def test_compose_topology_and_app_syntax(self):
        config = yaml_file(39,'compose.yaml')
        services = config['services']
        self.assertEqual(set(services),{'api_a','api_b','postgres','redis'})
        self.assertEqual(services['api_a']['environment'],services['api_b']['environment'])
        self.assertIn('@postgres:5432/booking',services['api_a']['environment']['DATABASE_URL'])
        self.assertEqual(services['api_a']['environment']['REDIS_HOST'],'redis')
        for suffix,port in [('a',8001),('b',8002)]:
            service = services['api_'+suffix]
            self.assertEqual(service['ports'],[f'127.0.0.1:{port}:5000'])
            self.assertEqual(set(service['depends_on']),{'postgres','redis'})
        for service in ('postgres','redis'):
            self.assertNotIn('ports',services[service])
        self.assertIn('./init.sql:/docker-entrypoint-initdb.d/init.sql:ro',services['postgres']['volumes'])
        ast.parse((practice(39)/'app.py').read_text())
        reqs = (practice(39)/'requirements.txt').read_text().splitlines()
        self.assertEqual([n.split('==')[0] for n in reqs],['Flask','redis','psycopg[binary]'])
        self.assertTrue(all(re.fullmatch(r'[^=]+==\d+\.\d+\.\d+',n) for n in reqs))
        docker = (practice(39)/'Dockerfile').read_text()
        self.assertIn('COPY app.py .',docker)
        self.assertIn('COPY requirements.txt .',docker)

    def test_sql_seed_fixture_not_pg_integration(self):
        sql = (practice(39)/'init.sql').read_text()
        with closing(sqlite3.connect(':memory:')) as conn:
            conn.executescript(sql)
            conn.executescript(sql)
            self.assertEqual(conn.execute('SELECT * FROM bookings').fetchall(),
                             [('BK-204','customer-17','confirmed')])

    def test_event_contract(self):
        event = json.loads((practice(44)/'booking.confirmed.v1.json').read_text())
        self.assertEqual(event['eventType'],'booking.confirmed.v1')
        self.assertEqual((event['eventId'],event['correlationId'],event['data']['bookingId']),
                         ('evt-1042','req-784','b-420'))
        self.assertTrue(event['occurredAt'].endswith('Z'))
        self.assertEqual(datetime.fromisoformat(event['occurredAt'].replace('Z','+00:00')).utcoffset().total_seconds(),0)

    def test_alert_fixture_timeline_not_promql_engine(self):
        cases = yaml_file(57,'alerts.test.yml')
        rule = yaml_file(57,'alerts.yml')['groups'][0]['rules'][0]
        self.assertEqual(cases['rule_files'],['alerts.yml'])
        self.assertEqual(cases['evaluation_interval'],'1m')
        self.assertEqual(rule['for'],'5m')
        case, = cases['tests']
        ratio, attempts = case['input_series']
        self.assertEqual(rule['expr'],f"{ratio['series']} > 0.05 and {attempts['series']} >= 100")
        self.assertEqual(firing_minutes(ratio['values'], attempts['values']), [9,10,11,12])
        pending, fired = case['alert_rule_test']
        self.assertEqual((pending['eval_time'], pending['exp_alerts']),('8m',[]))
        self.assertEqual(fired['eval_time'],'9m')
        self.assertEqual(pending['alertname'],fired['alertname'])
        self.assertEqual(fired['alertname'],rule['alert'])
        self.assertEqual(fired['exp_alerts'],[{'exp_labels': {'service':'booking',**rule['labels']},
                                              'exp_annotations':rule['annotations']}])


if __name__ == '__main__':
    unittest.main()
