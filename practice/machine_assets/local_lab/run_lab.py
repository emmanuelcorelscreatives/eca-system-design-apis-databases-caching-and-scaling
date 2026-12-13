"""Deterministic lesson models. No network clients, services or real credentials."""
from collections import deque
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def session_trace(ttl, identity, seed_sql):
    # A Boolean represents an already verified signed session, not cookie crypto.
    signed_session = {'present': True}
    store = {'demo-session': (identity, ttl)}

    def server_identity(now):
        entry = store.get('demo-session')
        return entry[0] if entry and now < entry[1] else None

    observed = {'signed_after_replace': identity if signed_session['present'] else None,
                'server_after_replace': server_identity(0),
                'server_one_second_before_expiry': server_identity(ttl - 1),
                'server_at_expiry': server_identity(ttl)}
    signed_session.clear()
    store.pop('demo-session', None)
    observed.update({'signed_current_client_after_logout': signed_session.get('present', False),
                     'server_after_logout': server_identity(0)})
    with closing(sqlite3.connect(':memory:')) as conn:
        conn.executescript(seed_sql)
        observed['booking'] = list(conn.execute('SELECT * FROM bookings').fetchone())
    return observed


def event_routes(event, task_queue, fanout_queues):
    # One logical delivery opportunity per queue; no claim about receipt/ack.
    tasks = deque(['send-confirmation.v1'])
    queues = {name: deque([event['eventId']]) for name in fanout_queues}
    return {'task_queue': task_queue, 'first_worker_task': tasks.popleft(),
            'second_worker_task': tasks.popleft() if tasks else None,
            'fanout_event_ids': {name: queue.popleft() for name, queue in queues.items()}}


def alert_timeline(samples, ratio_floor, attempt_floor, hold_minutes):
    """Explicit missing minutes reset this model; not Prometheus staleness."""
    since = None
    result = {}
    for minute, sample in enumerate(samples):
        active = (sample is not None and Decimal(sample[0]) > Decimal(ratio_floor)
                  and sample[1] >= attempt_floor)
        if not active:
            since = None
            state = 'inactive'
        else:
            since = minute if since is None else since
            state = 'firing' if minute - since >= hold_minutes else 'pending'
        result[str(minute)] = state
    return result


def load_plan(phases, hold_statuses):
    """Integrate linear scheduled rates; do not generate load or simulate VUs."""
    streams = ('listings', 'slots', 'holds')
    totals = dict.fromkeys(streams, Fraction(0))
    for phase in phases:
        for name, start, end in zip(streams, phase['from'], phase['to'], strict=True):
            totals[name] += Fraction(start + end, 2) * phase['seconds']
    holds = totals['holds']
    return {'planned': {name: int(n) if n.denominator == 1 else str(n) for name, n in totals.items()},
            'all_success_confirmation_opportunities': (holds.numerator // holds.denominator + 3) // 4
            if holds.denominator == 1 else None,
            'example_selected_indices': [i for i, status in enumerate(hold_statuses) if i % 4 == 0 and status == 201]}


def run(fixture):
    l39, l44, l57, l58 = (fixture[key] for key in ('39', '44', '57', '58'))
    return {'39': session_trace(l39['ttl'], l39['identity'], (REPO/l39['seed']).read_text()),
            '44': event_routes(json.loads((REPO/l44['event']).read_text()), l44['task_queue'], l44['fanout_queues']),
            '57': {name: alert_timeline(samples, l57['ratio_floor'], l57['attempt_floor'], l57['hold'])
                   for name, samples in l57['scenarios'].items()},
            '58': load_plan(l58['phases'], l58['hold_statuses'])}


if __name__ == '__main__':
    print(json.dumps(run(json.loads((HERE/'inputs.json').read_text())), indent=2))
