"""Experiment 2: how many examples does a small trained network need to learn a + b mod 97?

One-hidden-layer network, one-hot inputs, squared activation, full-batch AdamW.
Training pairs are m = round(tau p) distinct random cells of the table; every other cell is
the test set. "Best" is the highest test accuracy seen at any check during training, which
favours the network: a real user could not pick that moment without seeing the test set.

Two details decide how fast this network learns the rule, so both are options:
  --init pytorch   nn.Linear's own starting weights and biases
  --init normal    every weight N(0, 0.1^2), biases 0 and not trained (the paper's network)
  --beta2          AdamW's second beta. 0.98 is usual for this task; PyTorch's default is 0.999

    python grokking_eval.py --tune      # try learning rates and weight decays
    python grokking_eval.py             # the sweep, 3 seeds per tau
"""
import argparse
import csv
import itertools
import os
import time

import torch
from torch import nn

P = 97
TAUS = (3, 6, 9.7, 15, 19, 25, 30, 40)


class SquareNet(nn.Module):
    def __init__(self, p, hidden=256, init="pytorch"):
        super().__init__()
        self.inp = nn.Linear(2 * p, hidden, bias=init == "pytorch")
        self.out = nn.Linear(hidden, p, bias=init == "pytorch")
        if init == "normal":
            nn.init.normal_(self.inp.weight, std=0.1)
            nn.init.normal_(self.out.weight, std=0.1)

    def forward(self, x):
        return self.out(self.inp(x) ** 2)


def addition_table(p, device):
    a = torch.arange(p, device=device).repeat_interleave(p)
    b = torch.arange(p, device=device).repeat(p)
    x = torch.cat([nn.functional.one_hot(a, p), nn.functional.one_hot(b, p)], dim=1).float()
    return x, (a + b) % p


def train_once(tau, seed, lr, weight_decay, steps, beta2=0.98, init="normal", p=P, check_every=20, device="cuda"):
    torch.manual_seed(seed)
    x, y = addition_table(p, device)
    order = torch.randperm(p * p, generator=torch.Generator().manual_seed(seed)).to(device)
    m = round(tau * p)
    train, test = order[:m], order[m:]
    xtr, ytr, xte, yte = x[train], y[train], x[test], y[test]
    net = SquareNet(p, init=init).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=weight_decay, betas=(0.9, beta2), fused=device == "cuda")
    best = torch.zeros((), device=device)
    for step in range(1, steps + 1):
        loss = nn.functional.cross_entropy(net(xtr), ytr)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        if step % check_every == 0 or step == steps:
            with torch.no_grad():
                test_acc = (net(xte).argmax(1) == yte).float().mean()
                best = torch.maximum(best, test_acc)
    with torch.no_grad():
        train_acc = (net(xtr).argmax(1) == ytr).float().mean()
    return dict(p=p, tau=tau, m=m, seed=seed, lr=lr, weight_decay=weight_decay, beta2=beta2, init=init, steps=steps,
                train_acc=train_acc.item(), final_test_acc=test_acc.item(), best_test_acc=best.item())


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--taus", type=float, nargs="+", default=list(TAUS))
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--lr", type=float, default=5e-3)
    ap.add_argument("--weight-decay", type=float, default=1.0)
    ap.add_argument("--beta2", type=float, default=0.98)
    ap.add_argument("--init", choices=("normal", "pytorch"), default="normal")
    ap.add_argument("--out", default="results/grokking.csv")
    args = ap.parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    start = time.time()
    fixed = dict(steps=args.steps, beta2=args.beta2, init=args.init, device=device)

    if args.tune:  # one seed that the sweep never uses, at sizes on both sides of the jump
        rows = []
        for lr, wd in itertools.product((1e-3, 3e-3, 1e-2), (1e-2, 1e-1, 1.0)):
            r = [train_once(t, 1000, lr, wd, **fixed) for t in (15, 19, 25)]
            rows += r
            print(f"lr {lr:g}  weight decay {wd:g}  best test at 15/19/25:", *(f"{x['best_test_acc']:.3f}" for x in r),
                  " train:", *(f"{x['train_acc']:.3f}" for x in r), flush=True)
        write_csv(args.out.replace(".csv", "_tuning.csv"), rows)
        print(f"{time.time() - start:.0f} s")
        return

    rows = [train_once(t, s, args.lr, args.weight_decay, **fixed) for t in args.taus for s in range(args.seeds)]
    write_csv(args.out, rows)
    print(f"init {args.init}, lr {args.lr:g}, weight decay {args.weight_decay:g}, beta2 {args.beta2:g}, {args.steps} steps, chance = {1 / P:.3f}")
    print(f"{'m/p':>5} {'m':>5} {'table':>6} {'train':>6}  best test accuracy (each seed)   final")
    for t in args.taus:
        r = [x for x in rows if x["tau"] == t]
        print(f"{t:5.1f} {r[0]['m']:5d} {r[0]['m'] / P**2:6.1%} {min(x['train_acc'] for x in r):6.3f}  ",
              "  ".join(f"{x['best_test_acc']:.4f}" for x in r), "     ", "  ".join(f"{x['final_test_acc']:.4f}" for x in r))
    print(f"{time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
