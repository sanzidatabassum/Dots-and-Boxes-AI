"""Tkinter desktop interface. Run: python main.py"""
import csv
import random
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from datetime import datetime
from game import State, EDGES, BOX_EDGES
from minimax import choose_move
from heuristics import NAMES

BG='#101b2d'; PANEL='#182740'; TEXT='#eaf1ff'; MUTED='#a5b6d3'; BLUE='#49b7ff'; ORANGE='#ffac66'; COLORS={1:BLUE,2:ORANGE}


class GameApp:
    def __init__(self, root):
        self.root=root; root.title('Dots & Boxes — AI Lab'); root.configure(bg=BG); root.geometry('850x650'); root.minsize(790,610)
        self.mode=tk.StringVar(value='Human vs AI'); self.h1=tk.StringVar(value='H1'); self.h2=tk.StringVar(value='H4'); self.depth=tk.IntVar(value=3); self.first=tk.StringVar(value='Player 1')
        self.state=State(); self.edge_owners={}; self.pending=None; self.rng=random.Random(); self.nodes=0
        self.settings=('Human vs AI','H1','H4',3,1); self.last_move=None
        tk.Label(root,text='DOTS & BOXES',font=('Arial',25,'bold'),bg=BG,fg=TEXT).pack(pady=(16,0))
        tk.Label(root,text='CSE 4383  •  Minimax + alpha-beta pruning',font=('Arial',11),bg=BG,fg=MUTED).pack(pady=(0,14))
        layout=tk.Frame(root,bg=BG); layout.pack(fill='both',expand=True,padx=22,pady=(0,18))
        left=tk.Frame(layout,bg=PANEL,padx=18,pady=14); left.pack(side='left',fill='y',padx=(0,14))
        tk.Label(left,text='Game settings',font=('Arial',16,'bold'),bg=PANEL,fg=TEXT).pack(anchor='w',pady=(0,12))
        def dropdown(label,var,values):
            tk.Label(left,text=label,bg=PANEL,fg=MUTED,font=('Arial',10)).pack(anchor='w',pady=(6,3)); ttk.Combobox(left,textvariable=var,values=values,state='readonly',width=20).pack(anchor='w')
        dropdown('Mode',self.mode,['Human vs AI','AI vs AI','Human vs Human'])
        dropdown('Player 1 heuristic',self.h1,list(NAMES))
        dropdown('Player 2 / AI heuristic',self.h2,list(NAMES))
        dropdown('Search depth',self.depth,[1,2,3,4])
        dropdown('Starting player',self.first,['Player 1','Player 2'])
        tk.Button(left,text='Start new game',command=self.restart,bg=BLUE,fg=BG,font=('Arial',11,'bold'),relief='flat',padx=13,pady=8).pack(fill='x',pady=(17,8))
        for h,name in NAMES.items(): tk.Label(left,text=f'{h}  {name}',bg=PANEL,fg=MUTED,font=('Arial',10)).pack(anchor='w',pady=2)
        tk.Label(left,text='Complete a box to score 1\npoint and play again.',justify='left',bg=PANEL,fg=TEXT,font=('Arial',10),wraplength=185).pack(anchor='w',pady=(12,0))
        right=tk.Frame(layout,bg=BG); right.pack(side='left',fill='both',expand=True)
        scorebar=tk.Frame(right,bg=BG); scorebar.pack(fill='x')
        self.score_labels=[]
        for p in [1,2]:
            card=tk.Frame(scorebar,bg=PANEL,padx=14,pady=10); card.pack(side='left',fill='x',expand=True,padx=(0,6) if p==1 else (6,0))
            label=tk.Label(card,bg=PANEL,fg=COLORS[p],font=('Arial',12,'bold')); label.pack(); value=tk.Label(card,bg=PANEL,fg=TEXT,font=('Arial',25,'bold')); value.pack(); self.score_labels.append((label,value))
        self.status=tk.Label(right,bg=BG,fg=TEXT,font=('Arial',13,'bold')); self.status.pack(pady=10)
        self.canvas=tk.Canvas(right,width=450,height=388,bg=PANEL,highlightthickness=0,cursor='hand2'); self.canvas.pack(fill='both',expand=True); self.canvas.bind('<Configure>',lambda e:self.draw()); self.canvas.bind('<Button-1>',self.click); self.canvas.bind('<Motion>',self.hover); self.canvas.bind('<Leave>',lambda e:self.draw())
        self.footer=tk.Label(right,bg=BG,fg=MUTED,font=('Arial',10)); self.footer.pack(pady=(8,0))
        self.restart()

    def restart(self):
        if self.pending is not None:
            self.root.after_cancel(self.pending); self.pending=None
        mode=self.mode.get(); first=1 if self.first.get()=='Player 1' else 2
        self.settings=(mode,self.h1.get(),self.h2.get(),int(self.depth.get()),first)
        self.state=State(turn=first); self.edge_owners={}; self.nodes=0; self.last_move=None; self.refresh(); self.schedule()

    def is_ai(self,p):
        mode=self.settings[0]; return mode=='AI vs AI' or (mode=='Human vs AI' and p==2)

    def player_name(self,p):
        return f'AI {self.settings[p]}' if self.is_ai(p) else ('You' if self.settings[0]=='Human vs AI' else f'Player {p}')

    def geometry(self):
        w,h=self.canvas.winfo_width(),self.canvas.winfo_height(); size=max(1,min(w,h)-66); step=size/3; return (w-size)/2,(h-size)/2,step

    def draw(self,hover=None):
        if not hasattr(self,'canvas'): return
        c=self.canvas; c.delete('all'); x,y,d=self.geometry()
        for i,owner in enumerate(self.state.owners):
            if owner:
                r,col=divmod(i,3); c.create_rectangle(x+col*d+7,y+r*d+7,x+(col+1)*d-7,y+(r+1)*d-7,fill='#194c68' if owner==1 else '#67462e',outline=''); c.create_text(x+(col+.5)*d,y+(r+.5)*d,text=f'P{owner}',fill=COLORS[owner],font=('Arial',20,'bold'))
        for i,(r,col,r2,col2) in enumerate(EDGES):
            owner=self.edge_owners.get(i); color=COLORS[owner] if owner else '#42536e'; width=7 if owner else 3
            if hover==i and not owner: color=COLORS[self.state.turn]; width=5
            c.create_line(x+col*d,y+r*d,x+col2*d,y+r2*d,fill=color,width=width,capstyle='round')
        for r in range(4):
            for col in range(4):
                px,py=x+col*d,y+r*d; c.create_oval(px-6,py-6,px+6,py+6,fill=TEXT,outline='')

    def nearest(self,event):
        x,y,d=self.geometry(); best=None; distance=16
        for i,(r,c,r2,c2) in enumerate(EDGES):
            if i in self.edge_owners: continue
            x1,y1,x2,y2=x+c*d,y+r*d,x+c2*d,y+r2*d
            if r==r2: dist=abs(event.y-y1) if x1+7<event.x<x2-7 else 1000
            else: dist=abs(event.x-x1) if y1+7<event.y<y2-7 else 1000
            if dist<distance: distance,best=dist,i
        return best

    def hover(self,event):
        if not self.state.finished and not self.is_ai(self.state.turn): self.draw(self.nearest(event))

    def click(self,event):
        if self.state.finished or self.is_ai(self.state.turn):return
        e=self.nearest(event)
        if e is not None: self.move(e)

    def move(self,e):
        player=self.state.turn; self.edge_owners[e]=player; self.state=self.state.play(e); self.last_move=e; self.refresh()
        if self.state.finished: self.save_human_result()
        else: self.schedule()

    def schedule(self):
        if not self.state.finished and self.is_ai(self.state.turn): self.pending=self.root.after(250,self.ai_move)

    def ai_move(self):
        self.pending=None
        if self.state.finished or not self.is_ai(self.state.turn):return
        e,n=choose_move(self.state,self.settings[self.state.turn],self.settings[3],self.rng); self.nodes+=n; self.move(e)

    def refresh(self):
        for p,(label,value) in enumerate(self.score_labels,1): label.config(text=self.player_name(p)); value.config(text=str(self.state.score1 if p==1 else self.state.score2))
        if self.state.finished:
            win=1 if self.state.score1>self.state.score2 else 2; self.status.config(text=f'{self.player_name(win)} wins!',fg=COLORS[win])
        else: self.status.config(text=f'{self.player_name(self.state.turn)} — {"thinking…" if self.is_ai(self.state.turn) else "choose a line"}',fg=COLORS[self.state.turn])
        self.footer.config(text=f'Edges: {self.state.mask.bit_count()}/24   •   AI nodes searched: {self.nodes:,}'); self.draw()

    def save_human_result(self):
        if self.settings[0]!='Human vs AI':return
        folder=Path(__file__).resolve().parent/'results'; folder.mkdir(exist_ok=True); path=folder/'human_results.csv'; new=not path.exists()
        with path.open('a',newline='',encoding='utf-8') as f:
            w=csv.writer(f)
            if new:w.writerow(['date','heuristic','depth','starting_player','human_score','ai_score','winner'])
            w.writerow([datetime.now().isoformat(timespec='seconds'),self.settings[2],self.settings[3],self.settings[4],self.state.score1,self.state.score2,'Human' if self.state.score1>self.state.score2 else 'AI'])
        self.footer.config(text='Finished game saved to results/human_results.csv')

if __name__=='__main__':
    root=tk.Tk(); GameApp(root); root.mainloop()
