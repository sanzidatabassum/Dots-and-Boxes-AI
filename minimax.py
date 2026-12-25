"""Depth-limited minimax with alpha-beta pruning and extra-turn support."""
import random
from game import FULL, completed, legal_moves
from heuristics import evaluate, NAMES


def choose_move(state, heuristic='H4', depth=3, rng=None):
    if state.finished:
        raise ValueError('Game is finished')
    if heuristic not in NAMES or depth < 1:
        raise ValueError('Invalid heuristic or search depth')
    rng = rng if rng is not None else random.Random()
    root = state.turn
    diff = (state.score1-state.score2) * (1 if root == 1 else -1)
    nodes = 0
    def search(mask, d, turn, remaining, alpha, beta):
        nonlocal nodes
        nodes += 1
        if mask == FULL:
            # Exact terminal scores outrank all nonterminal estimates.
            return 1000 * (1 if d>0 else -1 if d<0 else 0) + 10*d
        if remaining == 0:
            return evaluate(mask, d, turn, root, heuristic)
        maximizing = turn == root
        best = -float('inf') if maximizing else float('inf')
        moves = legal_moves(mask)
        # Capturing moves first improves pruning without changing minimax.
        moves.sort(key=lambda e:len(completed(mask,e)),reverse=True)
        for e in moves:
            gain = len(completed(mask,e))
            result = search(mask | (1<<e), d + (gain if maximizing else -gain), turn if gain else 3-turn, remaining-1, alpha, beta)
            if maximizing:
                best = max(best,result)
                alpha = max(alpha,best)
            else:
                best = min(best,result)
                beta = min(beta,best)
            if beta <= alpha:
                break
        return best
    moves = legal_moves(state.mask)
    rng.shuffle(moves)  # seeded root tie-breaking for reproducibility
    moves.sort(key=lambda e:len(completed(state.mask,e)),reverse=True)
    chosen, best = moves[0], -float('inf')
    for e in moves:
        gain = len(completed(state.mask,e))
        value = search(state.mask | (1<<e), diff+gain, root if gain else 3-root, depth-1, best, float('inf'))
        if value > best:
            best, chosen = value,e
    return chosen, nodes
