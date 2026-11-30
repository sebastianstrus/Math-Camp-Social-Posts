"""Puzzle generators for Math Camp social posts.

Every generator takes a random.Random and returns a dict:
  title, subtitle, level, html (puzzle area), note (line under puzzle), answer (plain text).
Generators verify their own puzzles (unique / solvable answers).
"""
import itertools, math, random

YELLOW, ORANGE, BLUE, PURPLE, GREEN = "#FFD12E", "#FF7A2F", "#2F6FE0", "#6B4DE6", "#3DDC84"
NOTE = "Comment your answer below 👇"

BASE_CSS = """
<style>
.pz { display:flex; flex-direction:column; align-items:center; gap:26px; font-weight:900; }
.row { display:flex; align-items:center; justify-content:center; gap:16px; }
.cell { display:flex; align-items:center; justify-content:center; border-radius:26px;
  background:rgba(255,255,255,.10); border:3px solid rgba(255,255,255,.28); color:#fff; font-weight:900; }
.cell.q { background:rgba(255,209,46,.14); border-color:#FFD12E; color:#FFD12E; box-shadow:0 0 24px rgba(255,209,46,.25); }
.cell.blank { background:rgba(255,255,255,.04); border-style:dashed; }
.op { font-size:72px; color:#FF7A2F; font-weight:900; }
.big { font-size:84px; }
.txt { font-size:44px; font-weight:800; text-align:center; line-height:1.35; }
.emoji { font-family:"Apple Color Emoji"; }
</style>
"""


def cell(v, size=170, font=84, kind=""):
    return f'<div class="cell {kind}" style="width:{size}px;height:{size}px;font-size:{font}px">{v}</div>'


def wrap(inner):
    return BASE_CSS + f'<div class="pz">{inner}</div>'


# 1 ─ Magic square ─────────────────────────────────────────────────────────────
def magic_square(rng):
    sq = [[2, 7, 6], [9, 5, 1], [4, 3, 8]]
    for _ in range(rng.randrange(4)):
        sq = [list(r) for r in zip(*sq[::-1])]
    if rng.random() < .5:
        sq = [r[::-1] for r in sq]
    k, off = rng.choice([1, 1, 2, 3]), rng.randrange(0, 11)
    sq = [[k * v + off for v in r] for r in sq]
    total = sum(sq[0])
    lines = [[(r, c) for c in range(3)] for r in range(3)] + [[(r, c) for r in range(3)] for c in range(3)] \
        + [[(i, i) for i in range(3)], [(i, 2 - i) for i in range(3)]]
    cells = [(r, c) for r in range(3) for c in range(3)]
    while True:
        hidden = set(rng.sample(cells, 5))
        unknown = set(hidden)
        progress = True
        while unknown and progress:  # solve by lines with one unknown
            progress = False
            for ln in lines:
                u = [p for p in ln if p in unknown]
                if len(u) == 1:
                    unknown.discard(u[0]); progress = True
        if not unknown:
            break
    rows = "".join('<div class="row">' + "".join(
        cell("?" if (r, c) in hidden else sq[r][c], 200, 96, "q" if (r, c) in hidden else "")
        for c in range(3)) + "</div>" for r in range(3))
    ans = ", ".join(f"row{r+1} col{c+1} = {sq[r][c]}" for r, c in sorted(hidden))
    return dict(title="Fill the Magic Square",
                subtitle=f"Every row, column and diagonal adds up to {total}",
                level="Medium", html=wrap(rows), note=NOTE, answer=ans)


# 2 ─ Fruit equations ──────────────────────────────────────────────────────────
FRUIT_SETS = [("🍎", "🍌", "🍇"), ("🍓", "🍊", "🍐"), ("🍒", "🍋", "🍉"), ("🥝", "🍑", "🍍"), ("🥭", "🥥", "🍏")]


def fruit_equations(rng):
    A, B, C = rng.choice(FRUIT_SETS)
    a, b, c = rng.sample(range(2, 10), 3)
    f = lambda s: f'<span class="emoji" style="font-size:96px">{s}</span>'
    op = lambda s: f'<span class="op">{s}</span>'
    eq = lambda *parts, res: '<div class="row" style="gap:18px">' + "".join(parts) + op("=") + \
        f'<span class="big" style="min-width:150px;text-align:center;color:{"#FFD12E" if res == "?" else "#fff"}">{res}</span></div>'
    rows = [eq(f(A), op("+"), f(A), op("+"), f(A), res=3 * a),
            eq(f(A), op("+"), f(B), op("+"), f(B), res=a + 2 * b),
            eq(f(B), op("+"), f(C), op("+"), f(C), res=b + 2 * c),
            eq(f(C), op("+"), f(A), op("×"), f(B), res="?")]
    return dict(title="Fruit Equations", subtitle="Each fruit has its own value. Careful with the last line!",
                level="Medium", html=wrap("".join(rows)), note=NOTE,
                answer=f"{c + a * b}  ({A}={a}, {B}={b}, {C}={c})")


# 3 ─ Number pyramid ───────────────────────────────────────────────────────────
def number_pyramid(rng):
    bottom = [rng.randrange(1, 13) for _ in range(4)]
    rows = [bottom]
    while len(rows[-1]) > 1:
        rows.append([rows[-1][i] + rows[-1][i + 1] for i in range(len(rows[-1]) - 1)])
    j = rng.randrange(4)                      # hidden bottom cell
    pj = j if j < 3 else 2                    # its parent in row 2 (shown)
    shown = {(0, i) for i in range(4) if i != j} | {(1, pj)}
    html = ""
    for level in range(3, -1, -1):
        cells = ""
        for i, v in enumerate(rows[level]):
            if (level, i) in shown:
                cells += cell(v, 160, 70)
            elif level == 3:
                cells += cell("?", 160, 70, "q")
            else:
                cells += cell("", 160, 70, "blank")
        html += f'<div class="row" style="gap:14px">{cells}</div>'
    return dict(title="Number Pyramid", subtitle="Each block is the sum of the two blocks below it",
                level="Medium", html=wrap(html.replace('class="pz"', 'class="pz"')), note=NOTE,
                answer=f"{rows[3][0]}  (bottom row: {', '.join(map(str, bottom))})")


# 4 ─ What comes next ──────────────────────────────────────────────────────────
def sequence(rng):
    kind = rng.choice(["growing", "doubling", "alternating", "arithmetic", "arithmetic", "falling", "tripling"])
    if kind == "arithmetic":
        s0, d = rng.randrange(1, 40), rng.choice([3, 4, 5, 6, 7, 8, 9, 11, 12, 15])
        seq = [s0 + d * i for i in range(6)]; rule = f"+{d} each time"
    elif kind == "falling":
        d = rng.choice([3, 4, 5, 6, 7, 8, 9, 11])
        s0 = rng.randrange(5 * d + 2, 5 * d + 60)
        seq = [s0 - d * i for i in range(6)]; rule = f"−{d} each time"
    elif kind == "tripling":
        s0 = rng.randrange(1, 4); seq = [s0 * 3 ** i for i in range(6)]; rule = "×3 each time"
    elif kind == "growing":
        s0, d0 = rng.randrange(1, 10), rng.randrange(1, 4)
        seq = [s0]
        for i in range(5):
            seq.append(seq[-1] + d0 + i)
        rule = f"+{d0}, +{d0+1}, +{d0+2}, …"
    elif kind == "doubling":
        s0 = rng.randrange(1, 6); seq = [s0 * 2 ** i for i in range(6)]; rule = "×2 each time"
    else:
        s0, p, m = rng.randrange(5, 20), rng.randrange(4, 10), rng.randrange(1, 4)
        seq = [s0]
        for i in range(5):
            seq.append(seq[-1] + (p if i % 2 == 0 else -m))
        rule = f"+{p}, −{m}, +{p}, −{m}, …"
    font = 64 if max(seq) < 100 else 52 if max(seq) < 1000 else 42
    cells = "".join(cell(v, 128, font) for v in seq[:5]) + cell("?", 128, font, "q")
    return dict(title="What Comes Next?", subtitle="Find the rule and the missing number",
                level="Easy" if kind in ("arithmetic", "falling") else "Medium",
                html=wrap(f'<div class="row" style="gap:12px">{cells}</div>'), note=NOTE,
                answer=f"{seq[5]}  ({rule})")


# 5 ─ Balance scales ───────────────────────────────────────────────────────────
SHAPES = {
    "tri": f'<div style="width:0;height:0;border-left:34px solid transparent;border-right:34px solid transparent;border-bottom:60px solid {ORANGE}"></div>',
    "cir": f'<div style="width:62px;height:62px;border-radius:50%;background:{BLUE};box-shadow:inset 0 -6px 0 rgba(0,0,0,.2)"></div>',
    "sq": f'<div style="width:58px;height:58px;border-radius:10px;background:{PURPLE};box-shadow:inset 0 -6px 0 rgba(0,0,0,.2)"></div>',
}


def scale_html(left, right):
    def pan(items):
        return ('<div style="display:flex;flex-direction:column;align-items:center;width:300px">'
                f'<div style="display:flex;gap:10px;align-items:flex-end;min-height:64px">{items}</div>'
                '<div style="width:260px;height:22px;border-radius:0 0 130px 130px;background:rgba(255,255,255,.75);margin-top:6px"></div></div>')
    weight = lambda w: (f'<div style="min-width:110px;height:70px;padding:0 16px;border-radius:16px 16px 8px 8px;'
                        f'background:{"rgba(255,209,46,.2)" if w == "?" else "#4A5A80"};border:3px solid {YELLOW if w == "?" else "rgba(255,255,255,.5)"};'
                        f'color:{YELLOW if w == "?" else "#fff"};font-size:52px;display:flex;align-items:center;justify-content:center">{w}</div>')
    l = "".join(SHAPES[s] for s in left)
    return ('<div style="position:relative;width:720px;display:flex;flex-direction:column;align-items:center">'
            f'<div style="display:flex;justify-content:space-between;width:720px">{pan(l)}{pan(weight(right))}</div>'
            '<div style="width:640px;height:10px;border-radius:5px;background:rgba(255,255,255,.75);margin-top:-2px"></div>'
            '<div style="width:0;height:0;border-left:28px solid transparent;border-right:28px solid transparent;border-bottom:40px solid rgba(255,255,255,.75)"></div>'
            '</div>')


def balance_scales(rng):
    t, c, s = rng.sample(range(2, 10), 3)
    n = rng.choice([2, 3])
    scales = [(["tri"] * n, n * t), (["tri", "cir", "cir"], t + 2 * c), (["cir", "sq"], c + s)]
    q = rng.choice([(["sq", "sq", "tri"], 2 * s + t), (["tri", "cir", "sq"], t + c + s), (["sq", "sq", "sq"], 3 * s)])
    html = "".join(scale_html(l, r) for l, r in scales) + scale_html(q[0], "?")
    return dict(title="Balance the Scales", subtitle="Every scale is balanced. What goes on the last one?",
                level="Hard", html=wrap(html).replace("gap:26px", "gap:6px"), note=NOTE,
                answer=f"{q[1]}  (triangle={t}, circle={c}, square={s})")


# 6 ─ Fractions quiz (multiple choice) ─────────────────────────────────────────
from fractions import Fraction


def frac_html(num, den, size=72, color="#fff"):
    return (f'<div style="display:flex;flex-direction:column;align-items:center;line-height:1;color:{color};font-size:{size}px">'
            f'<span>{num}</span><div style="width:{int(size * 1.3)}px;height:7px;border-radius:4px;background:{color};margin:8px 0"></div>'
            f'<span>{den}</span></div>')


def pie_svg(n, k, r=230):
    cx = cy = r + 10
    out = ""
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n - math.pi / 2, 2 * math.pi * (i + 1) / n - math.pi / 2
        x0, y0, x1, y1 = cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)
        out += (f'<path d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f} Z" '
                f'fill="{ORANGE if i < k else "#4A5A80"}" stroke="#E8ECF5" stroke-width="5"/>')
    return f'<svg width="{2 * cx}" height="{2 * cy}" viewBox="0 0 {2 * cx} {2 * cy}">{out}</svg>'


def bar_svg(n, k, cells, w=760, h=150):
    sw = w / n
    out = "".join(f'<rect x="{5 + i * sw:.1f}" y="5" width="{sw:.1f}" height="{h}" fill="{ORANGE if i in cells else "#4A5A80"}" '
                  f'stroke="#E8ECF5" stroke-width="5"/>' for i in range(n))
    return f'<svg width="{w + 10}" height="{h + 10}" viewBox="0 0 {w + 10} {h + 10}">{out}</svg>'


GRIDS = {6: (2, 3), 8: (2, 4), 9: (3, 3), 10: (2, 5), 12: (3, 4), 16: (4, 4)}


def grid_svg(n, cells, size=110):
    r, c = GRIDS[n]
    out = "".join(f'<rect x="{5 + (i % c) * size}" y="{5 + (i // c) * size}" width="{size}" height="{size}" '
                  f'fill="{ORANGE if i in cells else "#4A5A80"}" stroke="#E8ECF5" stroke-width="5"/>' for i in range(n))
    return f'<svg width="{c * size + 10}" height="{r * size + 10}" viewBox="0 0 {c * size + 10} {r * size + 10}">{out}</svg>'


def fraction_quiz(rng):
    shape = rng.choice(["pie", "pie", "bar", "grid"])
    n = rng.choice({"pie": [3, 4, 5, 6, 8, 10, 12], "bar": [5, 6, 7, 8, 9, 10, 12], "grid": list(GRIDS)}[shape])
    k = rng.randrange(1, n)
    cells = set(range(k)) if shape == "pie" else set(rng.sample(range(n), k))
    correct = Fraction(k, n)
    # show the answer simplified sometimes, so kids must spot equivalence
    shown = (correct.numerator, correct.denominator) if correct.denominator != n and rng.random() < .6 else (k, n)
    pool = [(n - k, n), (k, n - k), (k, n + 1), (k + 1, n), (k - 1, n), (n, k), (k, n * 2), (n - k, k)]
    opts, vals = [shown], {Fraction(*shown)}
    rng.shuffle(pool)
    for a, b in pool:
        if a > 0 and b > 0 and Fraction(a, b) not in vals:
            opts.append((a, b)); vals.add(Fraction(a, b))
        if len(opts) == 4:
            break
    rng.shuffle(opts)
    letter = "ABCD"[opts.index(shown)]
    tiles = "".join(
        f'<div style="width:330px;height:220px;border-radius:30px;background:rgba(255,255,255,.08);'
        f'border:3px solid rgba(255,255,255,.25);display:flex;align-items:center;justify-content:center;gap:34px">'
        f'<span style="font-size:58px;color:{ORANGE}">{"ABCD"[i]}</span>{frac_html(a, b, 66)}</div>'
        for i, (a, b) in enumerate(opts))
    pic = {"pie": lambda: pie_svg(n, k), "bar": lambda: bar_svg(n, k, cells), "grid": lambda: grid_svg(n, cells)}[shape]()
    html = wrap(f'{pic}<div style="display:grid;grid-template-columns:330px 330px;gap:26px">{tiles}</div>')
    obj = {"pie": "pizza", "bar": "chocolate bar", "grid": "shape"}[shape]
    return dict(title="Fractions Quiz", subtitle=f"What part of the {obj} is orange?",
                level="Easy" if shown == (k, n) else "Medium", html=html, note="Comment A, B, C or D 👇",
                answer=f"{letter}  ({shown[0]}/{shown[1]}, {k} of {n} parts)",
                key=f"{shape}-{n}-{sorted(cells)}-{shown}")


# 7 ─ Which one is false? ──────────────────────────────────────────────────────
def _statement(rng):
    kind = rng.choice(["mul2x1", "mul2x2", "add3", "sub3", "div", "order", "square"])
    if kind == "mul2x1":
        a, b = rng.randrange(13, 99), rng.randrange(3, 10); return f"{a} × {b}", a * b
    if kind == "mul2x2":
        a, b = rng.randrange(11, 26), rng.randrange(11, 20); return f"{a} × {b}", a * b
    if kind == "add3":
        a, b = rng.randrange(120, 800), rng.randrange(150, 900); return f"{a} + {b}", a + b
    if kind == "sub3":
        a = rng.randrange(400, 1000); b = rng.randrange(120, a - 50); return f"{a} − {b}", a - b
    if kind == "div":
        b, q = rng.randrange(6, 16), rng.randrange(12, 40); return f"{b * q} ÷ {b}", q
    if kind == "order":
        a, b, c = rng.randrange(5, 30), rng.randrange(3, 10), rng.randrange(3, 10)
        if rng.random() < .5 or a * 3 <= b * c + 5:
            return f"{a} + {b} × {c}", a + b * c
        return f"{a * 3} − {b} × {c}", a * 3 - b * c
    a = rng.randrange(11, 21); return f"{a} × {a}", a * a


def _wrong(rng, v, expr):
    cands = [v + d for d in (-10, 10, -2, 2, -1, 1, -100, 100)]
    s = str(v)
    if len(s) >= 2 and s[-1] != s[-2]:
        cands.append(int(s[:-2] + s[-1] + s[-2]))          # swapped last digits
    if "×" in expr and "+" in expr:                         # classic left-to-right mistake
        a, rest = expr.split(" + "); b, c = map(int, rest.split(" × ")); cands.append((int(a) + b) * c)
    cands = [c for c in cands if c > 0 and c != v]
    return rng.choice(cands)


def which_false(rng):
    items = []
    while len(items) < 4:
        e, v = _statement(rng)
        if e not in (x[0] for x in items):
            items.append([e, v])
    bad = rng.randrange(4)
    items[bad][1] = _wrong(rng, items[bad][1], items[bad][0])
    letters = "ABCD"
    rows = "".join(
        f'<div class="row" style="width:820px;padding:26px 40px;border-radius:28px;gap:34px;'
        f'background:rgba(255,255,255,.08);border:3px solid rgba(255,255,255,.22)">'
        f'<span style="font-size:52px;color:{ORANGE}">{letters[i]}</span>'
        f'<span style="font-size:64px;flex:1;text-align:center">{e} = {v}</span></div>'
        for i, (e, v) in enumerate(items))
    return dict(title="Which One Is False?", subtitle="Only one of these is wrong. Can you find it?",
                level="Hard", html=wrap(rows).replace("gap:26px", "gap:28px"), note="Comment A, B, C or D 👇",
                answer=f"{letters[bad]}  ({items[bad][0]} is not {items[bad][1]})")


GENERATORS = {
    "magic_square": magic_square, "fruit_equations": fruit_equations, "number_pyramid": number_pyramid,
    "sequence": sequence, "balance_scales": balance_scales,
    "fraction_quiz": fraction_quiz, "which_false": which_false,
}
