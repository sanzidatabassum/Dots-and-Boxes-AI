# Dots and Boxes — CSE 4383 AI Game

A 4×4-dot, nine-box two-player game, implemented in Python using minimax and alpha-beta pruning. No third-party libraries are needed to play or run the experiments. Python 3.10+ is recommended.

## Start on Windows (সহজভাবে)

1. ZIP file extract করো (Extract All)।
2. Python 3.10 বা পরের version install করো। Installation-এর সময় **Add Python to PATH** tick করো।
3. VS Code-এ File > Open Folder দিয়ে Dots_and_Boxes folder খুলে নাও।
4. Terminal > New Terminal থেকে লিখো:

   ```powershell
   python main.py
   ```

   Windows-এ python command কাজ না করলে `py main.py` লিখো। চাইলে RUN_GAME.bat double-click করো।

5. Human vs AI select করো। Player 2 / AI heuristic থেকে H1/H2/H3/H4 বেছে নাও। Start new game click করো।
6. Board-এর ধূসর horizontal/vertical line-এ click করো। চার পাশ সম্পূর্ণ হলেই 1 point ও extra turn পাবে। মোট 9 boxes নেওয়ার পর game শেষ।
7. চারটি heuristic-এর সঙ্গে অন্তত একবার করে নিজে খেলো। Human vs AI game শেষ হলে real score automatically `results/human_results.csv`-এ যোগ হবে। প্রতিটি group member নিজে খেলবে এবং নিজের score আলাদাভাবে note করবে। Restart করলে অসম্পূর্ণ game save হবে না।
8. AI vs AI mode-এ দুইটি heuristic বেছে automatic match দেখতে পারো। Human vs Human mode-ও রয়েছে।

## Run the experiment

```powershell
python experiment.py
```

This runs six distinct heuristic pairings, 100 matches per pairing (600 games total), using search depth 3 edges and seed 4383. Each pairing alternates which heuristic goes first (50 games each). Each heuristic participates in 300 matches. Randomized root move ordering is seeded to vary tied choices reproducibly. All settings are identical across agents apart from the heuristic. The results are:

- results/games.csv: every game, assigned positions, scores, winner, seed, depth, explored nodes and runtime.
- results/pairwise.csv: wins/losses by matchup.
- results/summary.csv: overall games, wins, losses, win percentage, W/L ratio and average boxes.
- results/win_rates.png: chart generated from summary.csv (when provided).
- results/human_results.csv: generated only by completed human vs AI games.

A win-loss ratio is wins divided by losses, not a win percentage. With an odd total of nine boxes, a completed game cannot draw. Times vary across machines and warm-cache conditions; use them as descriptive only. To produce a smaller smoke test without overwriting results:
```powershell
python experiment.py --games 2 --output test_results
```

## Four evaluation functions

Let D = root player score minus opponent score, T = +1 if root has the next move, -1 otherwise, C = number of incomplete three-sided boxes, and S = number of legal edges that neither capture nor create a three-sided box.

- H1: 10D (score only).
- H2: 10D + tempo; tempo = 2T if S is odd, -2T otherwise. Safe-move parity is an approximate tempo feature, not an exact game solution.
- H3: 10D + 7TC (immediate scoring opportunity / exposure to opponent).
- H4: 10D + tempo + 7TC (combines the two extra features).

All agents use the same minimax procedure, not four different search algorithms. Each edge placement uses one depth level. When a capture occurs the same player continues, so the search must keep maximizing or minimizing instead of alternating blindly. A terminal state returns the exact final score ordering with a large win/loss bonus. Alpha-beta pruning skips branches that cannot improve the current result.

## Files

- game.py: board edges, boxes, legal moves, scoring and extra turns.
- heuristics.py: board features and four scoring functions.
- minimax.py: adversarial search and move selection.
- main.py: graphical Tkinter interface.
- experiment.py: repeated tests and CSV generation.
- test_game.py: automated unit tests.
- RUN_GAME.bat: Windows launcher.

Run the tests:
```powershell
python -m unittest -v
```

## Assignment work still required
Play and document actual human matches; screenshot your own gameplay; write your own comparison and report; use your group's actual GitHub repository and contributions. Do not claim that simulated results are human gameplay. The supplied experiment is a finite-depth comparison, not proof of a globally optimal heuristic. Before submission rename the ZIP to the actual serial numbers and IDs required by the assignment. Understand the implementation before viva.
