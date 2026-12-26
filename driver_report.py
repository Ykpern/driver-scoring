"""Compare synthetic driver sessions, aggregate event rates by driver, and calculate a reproducible session ranking with explicit sample counts."""
from driving_score import score

def base_run(data):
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


from risk_profile import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
