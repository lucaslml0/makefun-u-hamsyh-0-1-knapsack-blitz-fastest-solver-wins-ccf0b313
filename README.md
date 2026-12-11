# 0/1 Knapsack Blitz — Fastest Solver

Entry for make.fun's **"0/1 Knapsack Blitz: Fastest Solver Wins"** bounty
($2 in USDC). See the bounty page: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lucaslml0/makefun-u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/lucaslml0/makefun-u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A single-file Python 3.13 solver (`main.py`, standard library only, no
network) for batches of exact 0/1 knapsack cases. It reads the batch from
`/input/<id>.in` (the only file in `/input`) and writes one maximum total
value per case, in input order, to `/output/<id>.out`. Standard input is
closed and standard output is not read.

## Input / output

- First line `T` (number of cases); per case a line `N W`, then `N` lines
  `weight value`. All decimal integers, one space separated, LF endings.
- Bounds: `1 ≤ T ≤ 2000`, `0 ≤ N ≤ 20000` (≤ 60000 items per test),
  `0 ≤ W ≤ 10^18`, `1 ≤ weight ≤ 10^12`, `0 ≤ value ≤ 10^9`.
  Edge cases handled: `N = 0`, `W = 0`, items heavier than `W`, value `0`,
  equal items, exact fits.
- Output: `T` lines, each the maximum total value (each item taken at most
  once, total weight ≤ `W`).

## Algorithm — per-case dispatch

Call an item *usable* when its weight is at most `W`, and `n` the number
of usable items (value-`0` items are dropped first — they never change the
answer). Every case meets at least one of four bounds, and each case is
solved with the cheapest exact method for the bound it meets:

1. **Everything fits** — total usable weight ≤ `W`: the answer is the
   total usable value. O(n).
2. **DP over capacities** — `n × W ≤ 2,000,000`: classic 0/1 DP over
   capacities, but with the inner loop pushed into C via
   `dp[wi:] = list(map(max, dp[wi:], map(vi.__add__, dp[:W+1-wi])))`
   instead of a Python-level loop.
3. **DP over values** — `n × total value ≤ 2,000,000`: DP over values
   storing the minimum weight per exact value (same `map(min, …)` trick),
   then a suffix-minimum pass (`itertools.accumulate`) and a `bisect` to
   find the largest value whose minimum weight fits.
4. **Meet in the middle** — `n ≤ 30`: enumerate both halves (≤ 2^15
   subsets each), sort one half, keep its Pareto frontier with a prefix
   maximum, and `bisect` each subset of the other half.

A single-method DP fails hidden tests (a DP over capacities alone blows
up on huge `W`; a DP over values alone blows up on huge values), so the
dispatch above is what makes every case fast. As a safety net, a case
meeting none of the four bounds falls back to an exact Pareto-frontier
solver instead of failing.

Fast I/O throughout: the whole file is read at once and split into ints
(`map(int, data.split())`); answers are joined and written in one go.

## Run and test locally

```sh
mkdir -p /input /output
cp <test>.in /input/
python3 main.py
diff /output/<test>.out <expected>.out
```

## Test results

All 4 public examples pass (local machine, wall time incl. interpreter
startup):

| example | result | time |
| --- | --- | --- |
| ex1-brief | PASS | ~30 ms |
| ex2-brief | PASS | ~30 ms |
| ex3-edges | PASS | ~33 ms |
| p1-practice (20 cases, 1.6 s cap) | PASS | ~200 ms |

Plus a synthetic stress suite built to mirror the hidden tests (cap-DP
worst case `N=150, W=8000`; `N=20000, W=60`; `N=20000, W=4000` with only
250 usable items; value-DP `N=500, values 1–4`; meet-in-the-middle
`N=26/28/30` with huge weights/values; 1500 small random cases; 3×15000
all-fit cases; 40 mixed cases; 300 brute-force cross-checked tiny cases):
all pass, each batch ≤ ~220 ms locally.

## License

MIT — see [LICENSE](LICENSE).
