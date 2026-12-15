#!/usr/bin/env python3
"""
Exhaustive functional check of a transistor-level unsigned multiplier netlist.

Reads a (hierarchical) SPICE netlist, flattens it down to individual MOSFETs and
evaluates the circuit at switch level for every input pair (A, B), then compares
the output pins with A x B.

How the evaluation works
------------------------
* Transistors are grouped into channel-connected components (CCCs): sets of
  nets joined through source/drain terminals, not counting the supply rails.
  In a static CMOS design every CCC is one logic stage (a NAND2, an inverter,
  or the carry / sum stage of the mirror full adder).
* For each driven net, the pull-up condition is the OR over every conducting
  path to VDD of the AND of the transistor conditions on that path (PMOS on
  when its gate is 0, NMOS on when its gate is 1). The pull-down condition is
  computed the same way to GND.
* All input vectors are evaluated at once: each net value is a big integer
  with one bit per input pair (bit index = A * 2^W + B).
* For every driven net and every vector, the script also checks that exactly
  one of pull-up / pull-down conducts (no short circuit, no floating output).

Because it works from the transistors themselves, the check does not depend
on cell names or pin orders: it verifies the cells, their wiring and the
polarity bookkeeping all at once.

Usage
-----
    python3 check_multiplier.py ../../netlist/absolute_final.spice
    python3 check_multiplier.py NETLIST --top <subckt> --width 6 \
        --outputs p00,s1,z2,s19,z4,z5,z6,z7,z8,z9,z10,z11

Default output pins follow Table 4 of the project report (P0 ... P11).
"""

import argparse
import sys
from collections import defaultdict

DEFAULT_OUTPUTS = "p00,s1,z2,s19,z4,z5,z6,z7,z8,z9,z10,z11"
VDD_NAMES = {"dvdd", "vdd", "vpwr", "vccd1", "vcc", "vdd!"}
GND_NAMES = {"dgnd", "gnd", "vss", "vgnd", "vssd1", "0", "gnd!"}


# --------------------------------------------------------------------------- parsing
def read_lines(path):
    """Return logical SPICE lines: lower-cased, comments removed, '+' continuations joined."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            line = raw.rstrip("\n")
            for c in (";", "$ "):
                if c in line:
                    line = line[: line.index(c)]
            s = line.strip()
            if not s or s.startswith("*"):
                continue
            if s.startswith("+"):
                if out:
                    out[-1] += " " + s[1:].strip()
                continue
            out.append(s.lower())
    return out


def parse(path):
    subckts = {}            # name -> (ports, [element lines])
    top_body = []
    stack = []              # open .subckt definitions (SPICE allows nesting)
    in_control = False
    for line in read_lines(path):
        tok = line.split()
        key = tok[0]
        if key == ".control":
            in_control = True
            continue
        if key == ".endc":
            in_control = False
            continue
        if in_control:
            continue
        if key == ".subckt":
            ports = [t for t in tok[2:] if "=" not in t]
            stack.append(tok[1])
            subckts[tok[1]] = (ports, [])
        elif key == ".ends":
            if stack:
                stack.pop()
        elif key[0] in ("x", "m", "r"):
            (subckts[stack[-1]][1] if stack else top_body).append(tok)
    return subckts, top_body


def classify(tok, subckts):
    """Return ('sub', name, nodes) | ('fet', 'n'/'p', (d, g, s)) | ('res', a, b) | None."""
    words = [t for t in tok[1:] if "=" not in t]
    if not words:
        return None
    if tok[0][0] == "r":
        return ("res", words[0], words[1]) if len(words) >= 2 else None
    if tok[0][0] == "m":
        if len(words) < 5:
            return None
        model = words[4]
        nodes = words[:4]
    else:
        model = words[-1]
        nodes = words[:-1]
        if model in subckts:
            return ("sub", model, nodes)
    if "pfet" in model or "pmos" in model or model.startswith("p"):
        kind = "p"
    elif "nfet" in model or "nmos" in model or model.startswith("n"):
        kind = "n"
    else:
        return None
    if len(nodes) < 3:
        return None
    return ("fet", kind, tuple(nodes[:3]))


def flatten(subckts, top_body, top):
    fets = []
    wires = []              # resistor terminals: treated as the same logic net
    unknown = set()

    def norm(net):
        if net in VDD_NAMES:
            return "VDD"
        if net in GND_NAMES:
            return "GND"
        return net

    def walk(body, netmap, prefix, depth):
        if depth > 50:
            sys.exit("error: hierarchy too deep (recursive subcircuit?)")
        for tok in body:
            c = classify(tok, subckts)
            if c is None:
                unknown.add(tok[-1])
                continue

            def m(n):
                n = norm(n)
                if n in ("VDD", "GND"):
                    return n
                return netmap.get(n, prefix + n)

            if c[0] == "fet":
                d, g, s = (m(n) for n in c[2])
                fets.append((c[1], d, g, s))
            elif c[0] == "res":
                wires.append((m(c[1]), m(c[2])))
            else:
                ports, sub_body = subckts[c[1]]
                if len(c[2]) != len(ports):
                    sys.exit(f"error: instance {tok[0]} of {c[1]} has {len(c[2])} nodes, "
                             f"subckt has {len(ports)} ports")
                child = {}
                for p, n in zip(ports, c[2]):
                    child[norm(p)] = m(n)
                walk(sub_body, child, prefix + tok[0] + "/", depth + 1)

    if top is not None:
        if top not in subckts:
            sys.exit(f"error: subckt '{top}' not found. Available: {', '.join(sorted(subckts))}")
        ports = subckts[top][0]
        walk(subckts[top][1], {norm(p): norm(p) for p in ports}, "", 0)
    else:
        walk(top_body, {}, "", 0)
    return fets, wires, unknown


def merge_wires(fets, wires, keep):
    """Merge nets joined by (parasitic) resistors; prefer rail and port names."""
    if not wires:
        return fets
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def rank(n):
        return (n not in ("VDD", "GND"), n not in keep, "/" in n, len(n), n)

    for a, b in wires:
        ra, rb = find(a), find(b)
        if ra != rb:
            if rank(rb) < rank(ra):
                ra, rb = rb, ra
            parent[rb] = ra
    if find("VDD") == find("GND"):
        sys.exit("error: resistors connect VDD to GND")
    f = lambda n: find(n) if n in parent else n
    return [(k, f(d), f(g), f(s)) for k, d, g, s in fets]


def pick_top(subckts, top_body):
    used = set()
    for _, body in subckts.values():
        for tok in body:
            c = classify(tok, subckts)
            if c and c[0] == "sub":
                used.add(c[1])
    roots = [s for s in subckts if s not in used]
    if len(roots) == 1:
        return roots[0]
    if top_body:
        return None
    sys.exit("error: cannot tell which subckt is the top cell; pass --top NAME. "
             f"Candidates: {', '.join(roots)}")


# --------------------------------------------------------------------------- evaluation
def build_cccs(fets):
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for _, d, _, s in fets:
        for n in (d, s):
            if n not in ("VDD", "GND"):
                find(n)
        if d not in ("VDD", "GND") and s not in ("VDD", "GND"):
            parent[find(d)] = find(s)

    groups = defaultdict(lambda: {"nets": set(), "fets": []})
    for f in fets:
        _, d, _, s = f
        anchor = d if d not in ("VDD", "GND") else s
        if anchor in ("VDD", "GND"):
            continue  # transistor between two rails: carries no logic
        g = groups[find(anchor)]
        g["fets"].append(f)
        for n in (d, s):
            if n not in ("VDD", "GND"):
                g["nets"].add(n)
    return list(groups.values())


def conduction(net, rail, adj, val, ALL):
    """OR over simple paths net -> rail of AND of transistor conduction masks."""
    total = 0
    stack = [(net, ALL, {net})]
    while stack:
        node, mask, seen = stack.pop()
        for kind, g, other in adj[node]:
            gv = val[g]
            on = gv if kind == "n" else (~gv & ALL)
            nm = mask & on
            if not nm:
                continue
            if other == rail:
                total |= nm
            elif other in ("VDD", "GND") or other in seen:
                continue
            else:
                stack.append((other, nm, seen | {other}))
    return total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("netlist")
    ap.add_argument("--top", help="top subckt name (default: auto-detect)")
    ap.add_argument("--width", type=int, default=6, help="operand width W (default 6)")
    ap.add_argument("--outputs", default=DEFAULT_OUTPUTS,
                    help="comma-separated output nets, LSB first (default: Table 4 of the report)")
    ap.add_argument("--a-prefix", default="a")
    ap.add_argument("--b-prefix", default="b")
    args = ap.parse_args()

    W = args.width
    N = 1 << (2 * W)                    # number of input pairs
    ALL = (1 << N) - 1
    outs = [o.strip().lower() for o in args.outputs.split(",")]

    subckts, top_body = parse(args.netlist)
    top = args.top.lower() if args.top else pick_top(subckts, top_body)
    fets, wires, unknown = flatten(subckts, top_body, top)
    keep = set(outs) | {f"{args.a_prefix}{i}" for i in range(W)} | {f"{args.b_prefix}{i}" for i in range(W)}
    fets = merge_wires(fets, wires, keep)
    if unknown:
        print(f"warning: ignored elements with unrecognised models: {', '.join(sorted(unknown))}")
    if not fets:
        sys.exit("error: no transistors found in the netlist")

    n_p = sum(1 for f in fets if f[0] == "p")
    print(f"Netlist          : {args.netlist}")
    print(f"Top cell         : {top if top else '(top-level body)'}")
    print(f"Transistors      : {len(fets)}  ({n_p} PMOS, {len(fets) - n_p} NMOS)")
    if wires:
        print(f"Resistors        : {len(wires)}  (parasitic wire segments, merged into their nets)")

    # input bit masks: vector index k = A * 2^W + B
    val = {"VDD": ALL, "GND": 0}
    for i in range(W):
        ma = mb = 0
        for k in range(N):
            if (k >> W) >> i & 1:
                ma |= 1 << k
            if (k & ((1 << W) - 1)) >> i & 1:
                mb |= 1 << k
        val[f"{args.a_prefix}{i}"] = ma
        val[f"{args.b_prefix}{i}"] = mb

    cccs = build_cccs(fets)
    gate_nets = {g for _, _, g, _ in fets}
    for c in cccs:
        c["gates"] = {f[2] for f in c["fets"]}
        c["driven"] = sorted(n for n in c["nets"] if n in gate_nets or n in outs)
        adj = defaultdict(list)
        for kind, d, g, s in c["fets"]:
            adj[d].append((kind, g, s))
            adj[s].append((kind, g, d))
        c["adj"] = adj

    missing_in = [n for c in cccs for n in c["gates"]
                  if n not in val and not any(n in cc["nets"] for cc in cccs)]
    if missing_in:
        sys.exit(f"error: gate nets with no driver: {', '.join(sorted(set(missing_in))[:10])}. "
                 "Check input names (--a-prefix/--b-prefix) and --top.")

    # evaluate stages in dependency order
    pending = list(cccs)
    problems = 0
    while pending:
        ready = [c for c in pending if all(g in val for g in c["gates"])]
        if not ready:
            sys.exit("error: combinational loop or undriven gate; cannot order the stages")
        for c in ready:
            for n in c["driven"]:
                pu = conduction(n, "VDD", c["adj"], val, ALL)
                pd = conduction(n, "GND", c["adj"], val, ALL)
                fight, floating = pu & pd, ~(pu | pd) & ALL
                if fight or floating:
                    problems += 1
                    if problems <= 10:
                        what = "short (pull-up and pull-down both on)" if fight else "floating"
                        k = ((fight or floating) & -(fight or floating)).bit_length() - 1
                        print(f"  net {n}: {what} for {bin(fight | floating).count('1')} vectors, "
                              f"e.g. A={k >> W}, B={k & ((1 << W) - 1)}")
                val[n] = pu
            pending.remove(c)
    print(f"Logic stages     : {len(cccs)}  (channel-connected components)")

    absent = [o for o in outs if o not in val]
    if absent:
        sys.exit(f"error: output nets not found: {', '.join(absent)}. Use --outputs.")

    mismatches = 0
    examples = []
    for k in range(N):
        a, b = k >> W, k & ((1 << W) - 1)
        got = sum(((val[o] >> k) & 1) << i for i, o in enumerate(outs))
        if got != a * b:
            mismatches += 1
            if len(examples) < 10:
                examples.append(f"  A={a:2d} B={b:2d}: expected {a * b}, got {got}")

    print(f"Output pins      : {', '.join(outs)}  (P0 ... P{len(outs) - 1})")
    print(f"Input pairs      : {N}  (all {1 << W} x {1 << W})")
    print(f"Mismatches       : {mismatches}")
    print(f"Drive problems   : {problems}  (shorts or floating outputs)")
    for e in examples:
        print(e)
    ok = mismatches == 0 and problems == 0
    print("RESULT           : " + ("PASS - P = A x B for every input pair" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
