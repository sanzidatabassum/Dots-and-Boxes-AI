import unittest, random
from game import State, BOX_EDGES, EDGES, legal_moves
from minimax import choose_move

class GameTests(unittest.TestCase):
    def test_board(self):
        self.assertEqual(len(EDGES),24); self.assertEqual(len(BOX_EDGES),9)
    def test_capture_extra_turn(self):
        s=State()
        for edge in BOX_EDGES[0][:3]: s=s.play(edge)
        turn=s.turn; s=s.play(BOX_EDGES[0][3]); self.assertEqual(s.turn,turn); self.assertEqual(sum((s.score1,s.score2)),1)
    def test_double_box(self):
        shared=set(BOX_EDGES[0]) & set(BOX_EDGES[1]); e=shared.pop(); s=State()
        for a in set(BOX_EDGES[0]+BOX_EDGES[1])-{e}:s=s.play(a)
        turn=s.turn; s=s.play(e); self.assertEqual(s.turn,turn); self.assertEqual(s.score1+s.score2,2)
    def test_duplicate(self):
        with self.assertRaises(ValueError):State().play(0).play(0)
    def test_ai_full_games(self):
        for h in ('H1','H2','H3','H4'):
            s=State(); rng=random.Random(5)
            while not s.finished:
                e,n=choose_move(s,h,3,rng); self.assertIn(e,legal_moves(s.mask)); self.assertGreater(n,0); s=s.play(e)
            self.assertEqual(s.score1+s.score2,9); self.assertNotIn(0,s.owners)
    def test_ai_takes_last_box(self):
        s=State()
        for e in range(24):
            if e!=23:s=s.play(e)
        self.assertEqual(choose_move(s,'H4',3,random.Random(1))[0],23)

if __name__=='__main__':unittest.main()
