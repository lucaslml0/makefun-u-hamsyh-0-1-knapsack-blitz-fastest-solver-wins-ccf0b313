"""0/1 knapsack batch solver (make.fun "0/1 Knapsack Blitz" bounty).

Reads the batch from /input/<id>.in (the only file in /input) and writes
one answer per case to /output/<id>.out. Standard library only.

Per case, with n = number of usable items (weight <= W):
  - n == 0                     -> 0
  - total usable weight <= W   -> total usable value (everything fits)
  - n * W <= 2_000_000         -> DP over capacities
  - n * total value <= 2M      -> DP over values (min weight per value)
  - otherwise (n <= 30)        -> meet in the middle
Every case meets at least one of the four bounds, so this is exact.
The two DPs use C-level map/max/min loops instead of Python-level inner
loops, which is what keeps them fast under the time caps.
"""

import os
from bisect import bisect_right
from itertools import accumulate

CAP = 2_000_000


def dp_capacity(items, W):
    """Max value with capacity W. dp[w] = best value using weight <= w."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        # dp[wi:] = max(dp[wi:], dp[:W+1-wi] + vi), evaluated on a snapshot
        # so each item is used at most once. map/max run at C speed.
        dp[wi:] = list(map(max, dp[wi:], map(vi.__add__, dp[:W + 1 - wi])))
    return dp[W]


def dp_value(items, W, V):
    """Min weight achieving each exact value; answer = largest v with dp[v] <= W."""
    INF = W + 1  # any weight above W is "unreachable / useless"
    dp = [INF] * (V + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = list(map(min, dp[vi:], map(wi.__add__, dp[:V + 1 - vi])))
    # dp[v] = min weight for value >= v (suffix minima, C-level accumulate),
    # then the answer is the largest v whose min weight fits.
    dp = list(accumulate(reversed(dp), min))[::-1]
    return bisect_right(dp, W) - 1


def pareto_frontier(items, W):
    """Exact fallback (only used if a case met none of the four bounds):
    nondominated (weight, value) pairs, built item by item."""
    front = {0: 0}
    for w, v in items:
        cand = {}
        for a, b in front.items():
            if a + w <= W:
                nw, nv = a + w, b + v
                if nv > cand.get(nw, -1):
                    cand[nw] = nv
        for nw, nv in cand.items():
            if nv > front.get(nw, -1):
                front[nw] = nv
        best = -1
        keep = {}
        for a in sorted(front):
            b = front[a]
            if b > best:
                best = b
                keep[a] = b
        front = keep
    return max(front.values())


def meet_in_middle(items, W):
    """n <= 30: enumerate both halves, sort + prefix-max one side, bisect."""
    h = len(items) // 2
    first, second = items[:h], items[h:]

    def subsets(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(x + w, y + v) for x, y in res if x + w <= W]
        return res

    left = subsets(first)
    right = subsets(second)
    right.sort()
    # Pareto frontier of the right half: strictly increasing values.
    ws = []
    vs = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            ws.append(w)
            vs.append(v)
    ans = 0
    for w, v in left:
        j = bisect_right(ws, W - w) - 1
        if j >= 0:
            t = v + vs[j]
            if t > ans:
                ans = t
    return ans


def solve_case(items, W):
    """items: usable (weight <= W), value > 0. Returns the max total value."""
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cap_cost = n * W
    val_cost = n * total_v
    if cap_cost <= CAP and cap_cost <= val_cost:
        return dp_capacity(items, W)
    if val_cost <= CAP:
        return dp_value(items, W, total_v)
    if n <= 34:
        return meet_in_middle(items, W)
    # Unreachable when every case meets one of the four bounds; exact
    # safety net so a surprise case degrades instead of exploding.
    return pareto_frontier(items, W)


def main():
    names = os.listdir("/input")
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name.rsplit(".", 1)[0]
    with open("/input/" + name, "rb") as f:
        data = list(map(int, f.read().split()))
    idx = 0
    t = data[0]
    idx = 1
    out = []
    for _ in range(t):
        n_in, W = data[idx], data[idx + 1]
        idx += 2
        items = []
        for _ in range(n_in):
            w, v = data[idx], data[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
