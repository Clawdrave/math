# Testing the learning law

| script | what it does |
|---|---|
| `phase_transition.py` | samples random entries of the a + b mod p table, solves the equations exactly, and counts how much of the table follows |
| `grokking_eval.py` | trains small networks on the same task at p = 97 |
| `plot_results.py` | prints the table and draws `results/figure1.png` |
| `test_phase_transition.py` | checks the algebra against a slow textbook method |

```sh
python phase_transition.py
python phase_transition.py --primes 1499 --runs 14 --out results/phase_transition_1499
python grokking_eval.py
python grokking_eval.py --taus 9.7 12 15 17 --steps 20000 --out results/grokking_20000_steps.csv
python grokking_eval.py --init pytorch --lr 1e-2 --out results/grokking_pytorch_init.csv
python plot_results.py
python -m unittest
```

Needs numpy, PyTorch and matplotlib.

## Share of the table that follows, mean over runs

| examples ÷ *p* | 2.50 | 2.65 | 2.85 | 3.00 | 3.50 | 5.00 |
|---|--:|--:|--:|--:|--:|--:|
| the law | 0 | 0 | 0.7319 | 0.7835 | 0.8857 | 0.9784 |
| *p* = 97, 140 runs | 0.0255 | 0.0432 | 0.6812 | 0.7899 | 0.8888 | 0.9795 |
| *p* = 499, 140 runs | 0.0050 | 0.0053 | 0.7315 | 0.7826 | 0.8893 | 0.9787 |
| *p* = 1499, 14 runs | 0.0017 | 0.0018 | 0.7308 | 0.7860 | 0.8867 | 0.9781 |

## Best test accuracy of the networks, three seeds each

| examples ÷ *p* | 9.7 | 12 | 15 | 17 | 19 | 25 |
|---|--:|--:|--:|--:|--:|--:|
| 2,000 steps | 0.5–0.6% | | 9–15% | | 98–99.7% | 100% |
| 20,000 steps | 1–3% | 78–87% | 99.8–99.9% | 100% | | |
| 2,000 steps, PyTorch's own starting weights | 0% | | 0.1% | | 62–74% | 99.9–100% |

## What this does and doesn't show

- It supports the formula for how much follows from the examples. That's a test, not a proof.
- It can't show that *no* learner does better. No experiment can. That part rests on the proof in the paper.
- How many examples a network needs depends on how it's trained, so those numbers describe this network only.
