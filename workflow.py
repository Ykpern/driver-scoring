"""Compare synthetic driver sessions, aggregate event rates by driver, and calculate a reproducible session ranking with explicit sample counts."""
from app import score

def run(data):
    drivers = {}
    for session in data['sessions']:
        d = drivers.setdefault(session['driver'], [])
        d.extend(session['samples'])
    rankings = []
    for name, rows in drivers.items():
        s = score(rows)
        rankings.append({'driver': name, **s, 'events_per_100_samples': round(100 * sum(s['events'].values()) / len(rows), 2)})
    rankings.sort(key=lambda x: (-x['score'], x['driver']))
    return {'sessions': len(data['sessions']), 'drivers': rankings, 'model': 'illustrative synthetic scoring'}
