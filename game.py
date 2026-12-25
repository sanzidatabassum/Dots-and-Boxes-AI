"""Rules for a 4×4-dot board (9 boxes, 24 edges)."""
from dataclasses import dataclass

N = 4
EDGES = [(r,c,r,c+1) for r in range(N) for c in range(N-1)] + [(r,c,r+1,c) for r in range(N-1) for c in range(N)]
EDGE_ID = {e:i for i,e in enumerate(EDGES)}
BOX_EDGES = [tuple(EDGE_ID[e] for e in [(r,c,r,c+1),(r+1,c,r+1,c+1),(r,c,r+1,c),(r,c+1,r+1,c+1)]) for r in range(N-1) for c in range(N-1)]
BOX_MASKS = tuple(sum(1<<e for e in b) for b in BOX_EDGES)
NEAR = tuple(tuple(i for i,b in enumerate(BOX_EDGES) if e in b) for e in range(len(EDGES)))
FULL = (1<<len(EDGES))-1


def legal_moves(mask):
    return [e for e in range(len(EDGES)) if not mask & (1<<e)]


def completed(mask, edge):
    """Boxes completed by a previously unoccupied edge."""
    new_mask = mask | (1<<edge)
    return tuple(b for b in NEAR[edge] if new_mask & BOX_MASKS[b] == BOX_MASKS[b])


@dataclass(frozen=True)
class State:
    mask: int = 0
    score1: int = 0
    score2: int = 0
    turn: int = 1
    owners: tuple = (0,)*9

    @property
    def finished(self):
        return self.mask == FULL

    def play(self, edge):
        if not 0 <= edge < len(EDGES) or self.mask & (1<<edge):
            raise ValueError('Illegal move')
        boxes = completed(self.mask, edge)
        owners = list(self.owners)
        for b in boxes:
            owners[b] = self.turn
        gain = len(boxes)
        return State(self.mask | (1<<edge), self.score1 + (gain if self.turn == 1 else 0), self.score2 + (gain if self.turn == 2 else 0), self.turn if gain else 3-self.turn, tuple(owners))
