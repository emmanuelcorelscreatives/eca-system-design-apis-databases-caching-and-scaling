"""Pure worksheet arithmetic; all rates are assumptions, not benchmarks."""
from decimal import Decimal as D
from math import ceil


def fraction(value):
    value = D(str(value))
    if not value.is_finite() or not 0 <= value <= 1:
        raise ValueError('fraction must be finite and in [0, 1]')
    return value


def nonnegative(value):
    value = D(str(value))
    if not value.is_finite() or value < 0:
        raise ValueError('quantity must be finite and nonnegative')
    return value


def traffic(daily, peak_factor=10):
    average = nonnegative(daily) / D(86400)
    return average, average * nonnegative(peak_factor)


def capacity(hit='0.75', browse_peak_factor=4):
    """Lesson 12: return API req/s, jobs/s and origin ops/s per scenario."""
    hit = fraction(hit)
    rows = [(D(10), nonnegative(browse_peak_factor), 1-hit),
            (D(1), D(8), D(2)), (D('0.5'), D(8), D(2)),
            (D(1), D(2), D(1))]
    result = {}
    for scenario in ('average', 'peak', 'growth'):
        rates = [rate * (1 if scenario == 'average' else peak) *
                 (10 if scenario == 'growth' else 1) for rate, peak, _ in rows]
        result[scenario] = (sum(rates[:3]), rates[3],
                            sum(rate * row[2] for rate, row in zip(rates, rows)))
    return result


def cache_loss(searches=1200, protected=80, safe=500, headroom=70, cost=1):
    """Lesson 35: clamp an overcommitted search budget to zero, never negative."""
    searches, protected, safe, headroom, cost = map(
        nonnegative, (searches, protected, safe, headroom, cost))
    if cost == 0:
        raise ValueError('miss cost must be positive')
    budget = max(D(0), safe-protected-headroom)
    admitted = min(searches, budget/cost)
    return {'totals': [searches*(1-hit)*cost+protected
                       for hit in (D('.9'), D('.7'), D(0))],
            'budget': budget, 'admitted': admitted, 'shed': searches-admitted,
            'reserved_over_capacity': protected+headroom > safe}


def desired_pods(incoming, target=24, minimum=5, maximum=20):
    incoming, target = nonnegative(incoming), nonnegative(target)
    if target == 0 or not 1 <= minimum <= maximum:
        raise ValueError('positive target and ordered positive pod bounds required')
    return min(maximum, max(minimum, ceil(incoming/target)))


def pool_budget(steady=8, surge=2, pool=8, ceiling=120, reserved=24, workers=16):
    values = (steady, surge, pool, ceiling, reserved, workers)
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError('connection and instance counts must be nonnegative integers')
    demand = (steady+surge)*pool
    available = ceiling-reserved-workers
    return demand, available, demand <= available


def worked_results():
    return {
        'L07 browse daily/average/peak': [2000000, *[f'{x:.2f}' for x in traffic(2000000)]],
        'L08 average in flight': str(D('231.5')*D('.2')),
        'L09 raw booking GB/year': str(D(10000)*2*365/1000000),
        'L10 changed write allocation/headroom ms': [sum((100,150,300,450,100)), 900-sum((100,150,300,450,100))],
        'L12 API/jobs/origin peak': [str(x) for x in capacity()['peak']],
        'L12 origin peak at hits .50/.75/.90': [str(capacity(h)['peak'][2]) for h in ('.50','.75','.90')],
        'L35 outage admitted/shed': [str(cache_loss()[k]) for k in ('admitted','shed')],
        'L41 pool demand/budget/safe': list(pool_budget()),
        'L42 pods normal/intermediate/peak/capped': [desired_pods(x) for x in (120,300,480,1000)],
        'L70 cache-loss refused searches/s': 400-100,
        'L70 holds admitted/refused with confirmation reserve': [30-8,40-(30-8)],
    }


if __name__ == '__main__':
    import json
    print(json.dumps(worked_results(), indent=2))
