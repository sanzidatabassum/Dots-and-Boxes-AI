"""Four evaluation functions, always from the root player's perspective."""
from functools import lru_cache
from game import BOX_MASKS, NEAR, legal_moves

NAMES = {'H1':'Score only', 'H2':'Safe moves', 'H3':'Capture / risk', 'H4':'Combined'}

@lru_cache(maxsize=180000)
def features(mask):
    sides = tuple((mask & b).bit_count() for b in BOX_MASKS)
    safe = 0
    for e in legal_moves(mask):
        if all(sides[b] <= 1 for b in NEAR[e]):
            safe += 1
    captures = sides.count(3)
    return safe, captures


def evaluate(mask, score_diff, turn, root, heuristic):
    # Score in units of 10; positive means good for root.
    score = 10 * score_diff
    if heuristic == 'H1':
        return score
    safe, captures = features(mask)
    sign = 1 if turn == root else -1
    # With no immediate capture, having an odd number of safe moves is a
    # rough tempo advantage. It is not a proof of the optimal endgame.
    tempo = sign * (2 if safe % 2 else -2) if safe else -2 * sign
    risk = 7 * sign * captures
    if heuristic == 'H2':
        return score + tempo
    if heuristic == 'H3':
        return score + risk
    if heuristic == 'H4':
        return score + tempo + risk
    raise ValueError('Unknown heuristic')
