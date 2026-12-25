"""Run every heuristic pairing, balancing first-player assignment."""
import argparse, csv, itertools, random, time
from pathlib import Path
from game import State
from minimax import choose_move
from heuristics import NAMES


def run(games=100, depth=3, seed=4383, output='results'):
    if games < 2 or games % 2 or depth < 1:
        raise ValueError('Games per pairing must be a positive even number; depth >= 1')
    path=Path(output); path.mkdir(parents=True,exist_ok=True)
    rng=random.Random(seed)
    rows=[]; pairs=[]
    total={h:[0,0,0,0,0] for h in NAMES} # games,wins,losses,draws,boxes
    for a,b in itertools.combinations(NAMES,2):
        w={a:0,b:0}; draws=0
        for i in range(games):
            h1,h2=(a,b) if i%2==0 else (b,a)
            game_seed=rng.randrange(2**32); gr=random.Random(game_seed)
            s=State(); nodes=0; start=time.perf_counter()
            while not s.finished:
                e,n=choose_move(s,h1 if s.turn==1 else h2,depth,gr)
                nodes+=n; s=s.play(e)
            winner=h1 if s.score1>s.score2 else h2 if s.score2>s.score1 else 'Draw'
            if winner=='Draw': draws+=1
            else: w[winner]+=1
            for h,score in [(h1,s.score1),(h2,s.score2)]:
                t=total[h]; t[0]+=1; t[1]+=winner==h; t[2]+=winner not in (h,'Draw'); t[3]+=winner=='Draw'; t[4]+=score
            rows.append([a,b,i+1,h1,h2,s.score1,s.score2,winner,game_seed,depth,nodes,round(time.perf_counter()-start,5)])
        pairs.append([a,b,games,w[a],w[b],draws]); print(f'{a} vs {b}: {w[a]}–{w[b]} (draws {draws})',flush=True)
    def write(name,header,data):
        with (path/name).open('w',newline='',encoding='utf-8') as f:
            wr=csv.writer(f); wr.writerow(header); wr.writerows(data)
    write('games.csv',['heuristic_a','heuristic_b','game','first','second','first_score','second_score','winner','game_seed','depth','nodes','seconds'],rows)
    write('pairwise.csv',['heuristic_a','heuristic_b','games','a_wins','b_wins','draws'],pairs)
    summary=[]
    for h,(n,w,l,d,boxes) in total.items():
        summary.append([h,NAMES[h],n,w,l,d,round(w/n*100,2),round(w/l,4) if l else 'N/A',round(boxes/n,3)])
    write('summary.csv',['heuristic','name','games','wins','losses','draws','win_percent','win_loss_ratio','mean_boxes'],summary)
    print('Results saved to',path.resolve()); return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--games',type=int,default=100); p.add_argument('--depth',type=int,default=3); p.add_argument('--seed',type=int,default=4383); p.add_argument('--output',default='results'); a=p.parse_args(); run(a.games,a.depth,a.seed,a.output)
