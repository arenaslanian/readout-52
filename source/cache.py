"""Compute split pieces for every glyph at both weights, plus the Split Unlit pieces; cache them."""
import sys, os, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from readout52 import *

WEIGHTS = {'regular': (44, 36), 'bold': (80, 48)}
UNLIT_SW = 16


def compute(data=None):
    data = dict(data or {})
    for w, (sw, gap) in WEIGHTS.items():
        if w in data:
            continue
        t = time.time()
        data[w] = {c: split_pieces(SPLIT_OVERRIDES.get(c, segs), sw, gap) for c, segs in BASE.items()}
        print(w, round(time.time() - t, 1), 's', file=sys.stderr)
    t = time.time()
    data['unlit'] = split_unlit_pieces([(data['regular'], (44 - UNLIT_SW) / 2), (data['bold'], 4.0)], UNLIT_SW)
    print('unlit', round(time.time() - t, 1), 's', file=sys.stderr)
    return data


def load(path='pieces.pkl', rebuild=False, unlit_only=False):
    if unlit_only and os.path.exists(path):
        with open(path, 'rb') as f:
            old = pickle.load(f)
        old.pop('unlit', None)
        data = compute(old)
        with open(path, 'wb') as f:
            pickle.dump(data, f)
        return data
    if rebuild or not os.path.exists(path):
        data = compute()
        with open(path, 'wb') as f:
            pickle.dump(data, f)
        return data
    with open(path, 'rb') as f:
        return pickle.load(f)


if __name__ == '__main__':
    load(rebuild='--unlit' not in sys.argv, unlit_only='--unlit' in sys.argv)
