"""Optional graph generation: python -m pip install matplotlib"""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent/'results'
with (p/'summary.csv').open() as f: rows=list(csv.DictReader(f))
fig,ax=plt.subplots(figsize=(8,4.6))
values=[float(r['win_percent']) for r in rows]
bars=ax.bar([r['heuristic'] for r in rows],values,color=['#71839e','#337ecc','#f59e42','#17a385'])
ax.bar_label(bars,fmt='%.1f%%',padding=4)
ax.axhline(50,color='#697386',linestyle='--',linewidth=1,label='50% benchmark')
ax.set_ylim(0,100);ax.set_ylabel('Win rate (%)');ax.set_title('Dots and Boxes — Heuristic comparison');ax.set_xlabel('Minimax evaluation heuristic'); ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(p/'win_rates.png',dpi=160)
