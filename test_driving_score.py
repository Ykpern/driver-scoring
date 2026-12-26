from driving_score import score
safe = {'speed_kmh': 40, 'limit_kmh': 50, 'acceleration_ms2': 0}
bad = {'speed_kmh': 80, 'limit_kmh': 50, 'acceleration_ms2': -4}
assert score([safe])['score'] == 100
assert score([safe, bad])['events'] == {'rapid_acceleration': 0, 'hard_braking': 1, 'speeding': 1}
assert score([safe, bad])['score'] < 100
print('3 checks passed')
