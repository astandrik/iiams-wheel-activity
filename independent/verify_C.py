"""Independent flow replication. Run with python3 -I -B verify_C.py [--write]. Standard library only."""
import csv
import hashlib
import json
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent / "evidence" / "panel.csv"
OUTPUT = HERE / "certificates-C.json"
CUTS = (700, 816)
CAP = 862
TICKS = 2_000_000_000
MASS, ROW, COL = 1404, 18, 13


def ticks(value):
    v = Fraction(value) * TICKS
    assert v.denominator == 1 and v.numerator % 2 == 0
    return v.numerator


def decimal(t):
    whole, frac = divmod(abs(t) * 5, 10**10)
    return ("-" if t < 0 else "") + f"{whole}.{frac:010d}".rstrip("0").rstrip(".")


def load():
    with PANEL.open(newline="", encoding="utf-8") as f:
        records = list(csv.DictReader(f))
    assert len(records) == len({r["id"] for r in records}) == 186
    assert all(r["free"] in ("0", "1") and (not r["day"] or int(r["day"]) >= 1)
               for r in records)
    rows, cols = [[r for r in records if r["arm"] == arm] for arm in ("tr8", "adlib")]
    assert len(rows) * ROW == len(cols) * COL == MASS
    blocks = []
    for start in (585, 711):
        scores = []
        for r in rows:
            seq = [r["w" + str(start + 21*k)] for k in range(5)]
            scores.append(tuple(map(ticks, seq)) if all(seq) else None)
            if r["free"] == "1" or not r["day"]:
                assert scores[-1] is None  # warrants taking the minimum treated dates
        blocks.append(scores)
    return rows, cols, blocks


def returned(w):
    return w is not None and min(w[1:3]) < w[0] <= min(w[3:])


def entry(w):
    """Smallest radius in half-nanounits and whether that endpoint is excluded."""
    if w is None:
        return None
    low, high = min(w[1:3]), min(w[3:])
    closed = max(0, w[0] - high)
    strict = low - min(w[0], high)
    return max(closed, strict) // 2, strict >= closed


def possible(gate, e, right=False):
    return gate is not None and (gate[0] < e or (gate[0] == e and (right or not gate[1])))


def layers(x, y, cut, mask, fixed=None):
    """Upper/lower certificates over all admissible dates. Mass and scores scaled by 1404."""
    umax = vmin = pmin = excess = 0
    suffix = MASS
    ordered_upper = 0
    marked = ROW * sum(mask)
    for t in range(CAP, cut, -1):
        low = COL * sum(d < t for d in y)
        active = ROW * sum(d >= t for d in x)
        pos = ROW * sum(r and d >= t for r, d in zip(mask, x))
        neg = active - pos
        umax += pos
        vmin += max(0, low + neg - MASS)
        pmin += max(0, low + active - MASS)
        excess += low + active - MASS
        # Under equality P = excess all inactive rows must use low controls.
        suffix = min(suffix, low - (MASS - marked - neg))
        ordered_upper += min(pos, suffix - (marked - pos))
    assert pmin > 0
    bound = umax - vmin
    result = dict(U_ceiling=umax, V_floor=vmin, P_floor=pmin)
    if fixed is not None:
        bound = min(2*umax - fixed, fixed - 2*vmin)
        if fixed == excess:
            result["U_ceiling_at_fixed_P"] = ordered_upper
            bound = min(bound, 2*ordered_upper - fixed)
    result["U_minus_V_ceiling"] = bound
    return result


def transport(cost):
    """Integral successive shortest augmentations. Only finds witnesses, never certifies bounds."""
    m, n = len(cost), len(cost[0])
    src, end = m+n, m+n+1
    graph = [[] for _ in range(end+1)]

    def arc(i, j, capacity, price):
        fwd, rev = [j, capacity, price], [i, 0, -price]
        fwd.append(rev)
        rev.append(fwd)
        graph[i].append(fwd)
        graph[j].append(rev)
        return rev

    for i in range(m):
        arc(src, i, ROW, 0)
    for j in range(n):
        arc(m+j, end, COL, 0)
    flow = {(i, j): arc(i, m+j, COL, cost[i][j]) for i in range(m) for j in range(n)}
    left = MASS
    while left:
        dist, prev = [None]*len(graph), [None]*len(graph)
        dist[src] = 0
        queue, pending = deque([src]), {src}
        while queue:
            i = queue.popleft()
            pending.remove(i)
            for edge in graph[i]:
                j, room, price, back = edge
                if room and (dist[j] is None or dist[j] > dist[i]+price):
                    dist[j], prev[j] = dist[i]+price, edge
                    if j not in pending:
                        queue.append(j)
                        pending.add(j)
        path, j = [], end
        while j != src:
            path.append(prev[j])
            j = prev[j][3][0]
        amount = min(edge[1] for edge in path)
        for edge in path:
            edge[1] -= amount
            edge[3][1] += amount
        left -= amount
    return [(i, j, e[1]) for (i, j), e in flow.items() if e[1]]


def scores(plan, x, y, masks):
    # Replay the sparse witness directly from the gains, independently of the layer sums.
    assert all(w > 0 for _, _, w in plan)
    assert all(sum(w for i, j, w in plan if i == a) == ROW for a in range(len(x)))
    assert all(sum(w for i, j, w in plan if j == b) == COL for b in range(len(y)))
    values = []
    for c, r in zip(CUTS, masks):
        u = v = 0
        for i, j, w in plan:
            g = w * max(0, x[i]-max(y[j], c))
            if r[i]:
                u += g
            else:
                v += g
        values.append(dict(U=u, V=v, P=u+v, U_minus_V=u-v, share=str(Fraction(u, u+v))))
    return values


def main():
    rows, cols, blocks = load()
    x = [min(CAP, int(r["day"] or 1)) for r in rows]
    gates = [[entry(w) for w in block] for block in blocks]
    events = sorted({g[0] for group in gates for g in group if g is not None})
    base = [[returned(w) for w in block] for block in blocks]
    assert base == [[possible(g, 0) for g in group] for group in gates]

    def ids(masks):
        return [[rows[i]["id"] for i, mark in enumerate(r) if mark] for r in masks]

    def changes(masks, radius):
        changed = []
        for c, before, after, block in zip(CUTS, base, masks, blocks):
            for i, (old, new, w) in enumerate(zip(before, after, block)):
                if old == new:
                    continue
                assert new and w is not None
                a, b, d, f, h = w
                z = [min(a, f, h)+radius, b-radius, d-radius, f+radius, h+radius]
                assert returned(z) and max(abs(u-v) for u, v in zip(w, z)) <= radius
                changed.append([c, rows[i]["id"], list(map(decimal, z))])
        return changed

    result = dict(panel_sha256=hashlib.sha256(PANEL.read_bytes()).hexdigest(),
                  cuts=list(CUTS), mass_scale=MASS, coupling_fields=["tr8", "adlib", "units"],
                  edit_fields=["cut", "tr8", "five adjusted scores in calendar order"],
                  complete=[sum(w is not None for w in b) for b in blocks],
                  baseline_marks=ids(base), tr8_dates=dict(zip((r["id"] for r in rows), x)))
    for scenario in ("broad", "narrow"):
        y = [CAP if not r["day"] or (scenario == "broad" and r["free"] == "1")
             else min(CAP, int(r["day"])) for r in cols]
        targets = [layers(x, y, c, r) for c, r in zip(CUTS, base)]
        denoms = [v["U_ceiling"] + v["V_floor"] for v in targets]
        case = dict(adlib_dates=dict(zip((r["id"] for r in cols), y)), baseline_bounds=targets)
        for key, frozen in (("fixed_baseline_denominators", True), ("free_joint_table", False)):
            def masks_at(e, right):
                return [[possible(g, e, right) for g in group] for group in gates]

            def bounds(masks):
                return [layers(x, y, c, r, d if frozen else None)
                        for c, r, d in zip(CUTS, masks, denoms)]

            # A negative ceiling at the selected radius rules out it and every smaller one.
            e = next(v for v in events
                     if min(b["U_minus_V_ceiling"] for b in bounds(masks_at(v, True))) >= 0)
            at, after = masks_at(e, False), masks_at(e, True)
            exclusion = bounds(at)
            assert min(b["U_minus_V_ceiling"] for b in exclusion) < 0
            witness_radius = e+1
            edits = changes(after, witness_radius)
            # For a smaller positive increment, evaluate the same edit formula at that radius.
            gain_range = MASS * sum(CAP-c for c in CUTS)
            weight = 2*gain_range+1 if frozen else 0

            def price(i, j):
                return -sum(max(0, x[i]-max(c, y[j])) *
                            (weight*(2*r[i]-1) + 2*s[i]-1)
                            for c, r, s in zip(CUTS, base, after))

            plan = transport([[price(i, j) for j in range(len(y))] for i in range(len(x))])
            original = scores(plan, x, y, base)
            adjusted = scores(plan, x, y, after)
            assert all(v["U_minus_V"] > 0 for v in adjusted)
            assert [v["P"] for v in adjusted] == [v["P"] for v in original]
            if frozen:
                assert all(v["U"] == b["U_ceiling"] and v["V"] == b["V_floor"]
                           for v, b in zip(original, targets))
                case["sharp_joint_baseline"] = original
            else:
                assert all(v["U"] == b["U_ceiling"] and v["V"] == b["V_floor"]
                           for v, b in zip(adjusted, bounds(after)))
            case[key] = dict(infimum=decimal(e), attained=False, masks_at_infimum=ids(at),
                             exclusion=exclusion, right_only_marks=ids(
                                 [[s and not r for r, s in zip(a, b)] for a, b in zip(at, after)]),
                             example_radius=decimal(witness_radius), edits=edits,
                             original_at_witness_table=original, adjusted=adjusted,
                             coupling=[[rows[i]["id"], cols[j]["id"], w] for i, j, w in plan])
        result[scenario] = case
    # Optional stronger question: could one table attain both scenarios' baseline maxima?
    # At layer 862 every capped column must go to active unmarked rows (cut 700).
    broad, narrow = result["broad"], result["narrow"]
    active_neg = ROW * sum(d == CAP and not r for d, r in zip(x, base[0]))
    last_deficits = [active_neg - COL * sum(d == CAP for d in s["adlib_dates"].values())
                     for s in (broad, narrow)]
    assert min(last_deficits) > 0
    differing = [j for j, v in broad["adlib_dates"].items() if v != narrow["adlib_dates"][j]]
    assert all(broad["adlib_dates"][j] == CAP and narrow["adlib_dates"][j] <= CUTS[0]
               for j in differing)
    forced = COL * len(differing) * (CAP - CUTS[0])
    actual = narrow["sharp_joint_baseline"][0]["V"] - broad["sharp_joint_baseline"][0]["V"]
    assert forced != actual
    result["cross_scenario_obstruction"] = dict(
        columns=differing, last_layer_V_floors=last_deficits,
        required_V_change_at_700=actual, forced_V_change_at_700=forced)
    return result


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in ([], ["--write"]):
        raise SystemExit("Use python3 -I -B verify_C.py [--write] with assertions enabled")
    report = main()
    if sys.argv[1:]:
        OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    else:
        assert json.loads(OUTPUT.read_text(encoding="utf-8")) == report
    print("Checked", report["panel_sha256"], "with mass scale", MASS)
    for scenario in ("broad", "narrow"):
        out = report[scenario]
        print(scenario, out["sharp_joint_baseline"])
        for name in ("fixed_baseline_denominators", "free_joint_table"):
            v = out[name]
            print(name, "e >", v["infimum"], v["right_only_marks"],
                  [b["U_minus_V_ceiling"] for b in v["exclusion"]], v["adjusted"])
