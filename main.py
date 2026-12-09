import os
import sys

# Whole-grid single-bigint bidirectional BFS.
# One maze is a single Python int: bit r*C+c is cell (r, c), so one BFS layer
# expands the whole grid in a handful of bigint ops instead of one Python
# step per row or per cell. Left/right moves are masked so no bit spills
# across a row edge; up/down moves are shifts by C and the remaining-open
# mask clears anything past the grid. Both searches expand strictly one
# layer at a time, alternating; the first frontier/frontier meeting is
# exact (see _solve_maze). Imports are os + sys only: importing json costs
# ~10 ms CPU per run.

_TR = bytes.maketrans(b".SE#", b"1110")


def _row_clear(rows, r, c1, c2):
    # True when every cell of row r between columns c1..c2 inclusive is open.
    # rows[r] is LSB-first: bit c is column c.
    seg = ((1 << (c2 - c1 + 1)) - 1) << c1
    return rows[r] & seg == seg


def _col_clear(rows, bit, r1, r2):
    # True when every cell of column `bit` between rows r1..r2 is open.
    for r in range(r1, r2 + 1):
        if not rows[r] & bit:
            return False
    return True


def _solve_maze(op, rows, R, C, sr, sc, er, ec):
    # op: whole-grid open mask (bit r*C+c); rows: per-row LSB-first masks.
    manhattan = abs(sr - er) + abs(sc - ec)
    # Fast paths: a straight line or an L-shaped Manhattan path with no wall
    # in the way is the shortest possible route, so it is the answer.
    if sr == er:
        if _row_clear(rows, sr, min(sc, ec), max(sc, ec)):
            return manhattan
    elif sc == ec:
        if _col_clear(rows, 1 << sc, min(sr, er), max(sr, er)):
            return manhattan
    else:
        if _row_clear(rows, sr, min(sc, ec), max(sc, ec)) and \
                _col_clear(rows, 1 << ec, min(sr, er), max(sr, er)):
            return manhattan
        if _col_clear(rows, 1 << sc, min(sr, er), max(sr, er)) and \
                _row_clear(rows, er, min(sc, ec), max(sc, ec)):
            return manhattan
    # Edge masks for the horizontal shifts, built in closed form: the bits
    # of column 0 are the geometric series sum_r 2**(r*C), which is
    # (2**(R*C)-1) // (2**C-1); column C-1 is that shifted by C-1.
    allbits = (1 << (R * C)) - 1
    col0 = allbits // ((1 << C) - 1)
    keep_c1 = allbits ^ col0              # every column except c == 0
    keep_c0 = allbits ^ (col0 << (C - 1))  # every column except c == C-1
    # Bidirectional BFS. fa/fb are the current frontiers, rema/remb the
    # still-unvisited open cells. Depths da/db count layers from S and E.
    # After each single-layer expansion the new frontier is intersected with
    # the other side's frontier. Exactness: let L be the true shortest
    # distance. No meeting can happen at da+db < L (a shared cell would give
    # a path of that length), and at da+db == L the two frontiers must share
    # the cell at distance ceil(L/2) from S on a shortest path, so the first
    # meeting reports exactly L. A side whose frontier empties means E is
    # unreachable.
    sb = 1 << (sr * C + sc)
    eb = 1 << (er * C + ec)
    fa = sb
    fb = eb
    rema = op & ~sb
    remb = op & ~eb
    da = db = 0
    while True:
        da += 1
        fa = (((fa << 1) & keep_c1) | ((fa >> 1) & keep_c0) |
              (fa << C) | (fa >> C)) & rema
        if not fa:
            return -1
        rema &= ~fa
        if fa & fb:
            return da + db
        db += 1
        fb = (((fb << 1) & keep_c1) | ((fb >> 1) & keep_c0) |
              (fb << C) | (fb >> C)) & remb
        if not fb:
            return -1
        remb &= ~fb
        if fa & fb:
            return da + db


def solve(data):
    # data: the whole input file as bytes. Returns the answers as bytes.
    lines = data.split(b"\n")
    n = len(lines)
    pos = 0
    # Skip any leading empty lines (the spec has none; tolerate them).
    while pos < n and lines[pos] == b"":
        pos += 1
    t = int(lines[pos])
    pos += 1
    out = []
    for _ in range(t):
        while pos < n and lines[pos] == b"":
            pos += 1
        r, c = lines[pos].split()
        R = int(r)
        C = int(c)
        pos += 1
        rows = [0] * R
        op = 0
        sr = sc = er = ec = -1
        for k in range(R):
            row = lines[pos]
            pos += 1
            j = row.find(b"S")
            if j >= 0:
                sr = k
                sc = j
            j = row.find(b"E")
            if j >= 0:
                er = k
                ec = j
            # LSB-first row mask: bit c is column c (reversed row, base 2).
            m = int(row.translate(_TR)[::-1], 2)
            rows[k] = m
            op |= m << (k * C)
        out.append(str(_solve_maze(op, rows, R, C, sr, sc, er, ec)))
    return ("\n".join(out) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    for nm in names:
        if nm.endswith(".in"):
            name = nm
            break
    if name is not None:
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
            f.write(result)
        return
    # No /input case file (the listing's sample check): read stdin, print.
    data = sys.stdin.buffer.read()
    if data:
        sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()
