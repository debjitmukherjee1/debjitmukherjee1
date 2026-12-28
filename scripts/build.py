"""Builds the profile README and its images from the public Ledger data.

Everything shown is read from the Ledger (site/data/calls.json and summary.json in
debjitmukherjee1/ledger). Text is drawn as outlines so it looks the same everywhere.
Usage: python scripts/build.py [--calls FILE --summary FILE]
"""
import argparse, datetime as dt, html, json, pathlib, urllib.request
import uharfbuzz as hb

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "img"
SRC = "https://raw.githubusercontent.com/debjitmukherjee1/ledger/main/site/data/"
SITE = "https://debjitmukherjee.com"
MIN_DAYS = 15   # a call needs this many daily closes before its line is drawn

THEMES = {
    "dark":  dict(ink="#f0f6fc", mute="#9198a1", line="#30363d", pos="#3ddc97", neg="#ff7a5c", hold="#a8aab0", gold="#d9b45a"),
    "light": dict(ink="#1f2328", mute="#59636e", line="#d1d9e0", pos="#12805c", neg="#c43d1c", hold="#6e7781", gold="#8f6a12"),
}
RATING = {"BUY": "pos", "ACCUMULATE": "pos", "HOLD": "hold", "REDUCE": "neg", "SELL": "neg"}

# ---------------------------------------------------------------- text as outlines
def _face(name):
    return hb.Face(hb.Blob.from_file_path(str(ROOT / "fonts" / name)))
FACES = {"serif": _face("Newsreader.ttf"), "sans": _face("Geist.ttf"), "mono": _face("GeistMono.ttf")}
AXES = {"serif": {"opsz": 72, "wght": 400}, "sans": {"wght": 400}, "bold": {"wght": 600}, "mono": {"wght": 500}}

def text(s, x, y, size, fill, font="sans", anchor="start", track=0.0):
    f = hb.Font(FACES["sans" if font == "bold" else font])
    f.set_variations(AXES[font])
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
    hb.shape(f, buf, {"kern": True, "liga": True, "tnum": font != "serif"})
    k = size / f.face.upem
    width = sum(p.x_advance for p in buf.glyph_positions) * k + track * len(s)
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    d, cx = [], x
    for g, p in zip(buf.glyph_infos, buf.glyph_positions):
        ox, oy = cx + p.x_offset * k, y - p.y_offset * k
        pt = lambda a, b: f"{ox + a * k:.2f} {oy - b * k:.2f}"
        fn = hb.DrawFuncs()
        fn.set_move_to_func(lambda a, b, _: d.append("M" + pt(a, b)))
        fn.set_line_to_func(lambda a, b, _: d.append("L" + pt(a, b)))
        fn.set_quadratic_to_func(lambda a, b, c, e, _: d.append("Q" + pt(a, b) + " " + pt(c, e)))
        fn.set_cubic_to_func(lambda a, b, c, e, m, n, _: d.append("C" + pt(a, b) + " " + pt(c, e) + " " + pt(m, n)))
        fn.set_close_path_func(lambda _: d.append("Z"))
        f.draw_glyph(g.codepoint, fn, None)
        cx += p.x_advance * k + track
    return f'<path fill="{fill}" d="{"".join(d)}"/>'

def svg(w, h, title, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{html.escape(title)}</title><style>{css}</style>{body}</svg>\n")

def signed(v, dp=1):
    r = round(v, dp)
    return ("+" if r > 0 else "\u2212" if r < 0 else "") + f"{abs(r):.{dp}f}"

def day(s):
    return dt.date.fromisoformat(s)

# ---------------------------------------------------------------- the calls: one line each
LINE_CSS = """
.l{fill:none;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round}
"""
def ridges(calls, T, narrow):
    rows = sorted((c for c in calls if len(c["series"]) >= MIN_DAYS), key=lambda c: (c["call_date"], c["ticker"]))
    W = 440 if narrow else 880
    o, y = [], 0
    fs = 13
    gap = 27
    top = 18
    left, right = (124, W - 56) if narrow else (150, W - 70)
    t0 = min(day(c["series"][0]["d"]) for c in rows); t1 = max(day(c["series"][-1]["d"]) for c in rows)
    X = lambda d: left + (day(d) - t0).days / (t1 - t0).days * (right - left)
    end = top + gap * len(rows)
    m = dt.date(t0.year, t0.month, 1)
    while m <= t1:
        if m >= t0 and not (narrow and m.month % 2):
            x = X(m.isoformat())
            o.append(f'<path d="M{x:.1f} {top - 8:.1f}V{end:.1f}" stroke="{T["line"]}" stroke-width="1" stroke-dasharray="1 5"/>')
            o.append(text(m.strftime("%b"), x, end + 18, 12, T["mute"], anchor="middle"))
        m = dt.date(m.year + m.month // 12, m.month % 12 + 1, 1)
    for i, c in enumerate(rows):
        base, col = top + gap * i + 8, T[RATING[c["rating"]]]
        p0 = c["price_at_call"]
        pts = [(X(s["d"]), base - (s["c"] / p0 - 1) * 100 * 0.95) for s in c["series"]]
        ret = c["return_pct"]
        o.append(text(c["ticker"], 0, base + 4, fs, T["ink"], "bold"))
        o.append(text(c["rating"].capitalize(), 53 if narrow else 58, base + 4, fs if not narrow else 11, col))
        o.append(f'<path d="M{pts[0][0]:.1f} {base:.1f}H{right}" stroke="{T["line"]}" stroke-width="1"/>')
        o.append(f'<path class="l" stroke="{col}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + '"/>')
        o.append(f'<g><circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.6" fill="{col}"/>'
                 + text(signed(ret) + "%", W, base + 4, fs, T["ink"], anchor="end") + "</g>")
    return svg(W, round(end + 26), "Share price since each US call", "".join(o), LINE_CSS)

# ---------------------------------------------------------------- the game: a T-Rex in a tie, jumping the calls that went wrong
BODY = """
...........########.
..........##########
..........##o#######
..........##########
..........##########
..........#####.....
..........########..
#........#####......
#.......####tt#.....
##.....######t####..
###...######tt#..#..
############tt#.....
############tt#.....
.###########tt#.....
..###########t......
...###########......
....#########.......
.....########.......
"""
LEGS = ["""
......###.##........
......##...#........
......#....##.......
......##............
""", """
......###.##........
.......##..#........
........#..#........
...........##.......
"""]
def pixels(art, px, ink, tie, eye):
    """Pixel art as one path per colour, runs merged so no seams show."""
    out = {ink: "", tie: "", eye: ""}
    for r, row in enumerate(art.strip("\n").split("\n")):
        c = 0
        while c < len(row):
            n = c
            while n < len(row) and row[n] == row[c]:
                n += 1
            col = {"#": ink, "t": tie, "o": eye}.get(row[c])
            if col:
                out[col] += f"M{c * px} {r * px}h{(n - c) * px}v{px}h{-(n - c) * px}z"
            c = n
    return "".join(f'<path fill="{k}" d="{d}" shape-rendering="crispEdges"/>' for k, d in out.items() if d)

def game(calls, s, T, narrow):
    W, S, beat = (440, 235, 1.9) if narrow else (880, 330, 2.3)
    H, ground = (392, 342) if narrow else (352, 306)
    bg = "#0d1117" if T is THEMES["dark"] else "#ffffff"
    misses = sorted((c for c in calls if (c.get("signed_alpha") or 0) < 0), key=lambda c: c["signed_alpha"])[:4]
    k = max(1, len(misses))
    loop, dx, px = S * k, (26 if narrow else 60), 4
    o = []
    size = 40 if narrow else 50
    lines = ["I rate large caps in", "public, and keep the", "score."] if narrow else ["I rate large caps in public,", "and keep the score."]
    top = 62 if narrow else 48
    for i, h in enumerate(lines):
        o.append(text(h, 0, top + i * size * 1.06, size, T["ink"], "serif", track=-.5))
    best = max((c["signed_alpha"] for c in calls if c.get("direction")), default=0)
    o.append(text(f"HI {signed(best)}   {signed(s['avg_signed_alpha_pct'])}", W, 16, 15, T["mute"], "mono", "end"))
    # everything that scrolls, drawn twice (or more) so the loop never shows a gap
    tile = []
    marks = [(37, 6, 14), (96, 11, 6), (151, 5, 9), (208, 10, 16), (262, 7, 5), (301, 12, 11)]
    for i in range(k):
        for a, b, w in marks:
            if a < S:
                tile.append(f'<path d="M{i * S + a} {ground + b}h{w}" stroke="{T["mute"]}" stroke-width="2" opacity=".6"/>')
    for i, c in enumerate(misses):
        x = dx + 40 + S * (i + .5); h = 30 + min(26, abs(c["signed_alpha"]) * 9)
        tile.append(f'<g shape-rendering="crispEdges" fill="{T["neg"]}"><path d="M{x - 2:.0f} {ground - h - 12:.0f}h4v{h + 12:.0f}h-4z"/><path d="M{x - 10:.0f} {ground - h:.0f}h20v{h - 8:.0f}h-20z"/></g>')
        tile.append(text(f'{c["ticker"]} {signed(c["signed_alpha"])}', x, ground + 34, 13, T["neg"], "mono", "middle"))
    copies = W // loop + 2
    body = "".join(tile)
    o.append(f'<path d="M0 {ground}H{W}" stroke="{T["mute"]}" stroke-width="2"/>')
    o.append('<g class="s">' + "".join(f'<g transform="translate({n * loop} 0)">{body}</g>' for n in range(copies)) + "</g>")
    cloud = f'<path d="M0 16h52v-4h-8v-4h-8v-4h-16v4h-8v4h-12z" fill="none" stroke="{T["line"]}" stroke-width="2"/>'
    cy = 200 if narrow else 142
    o.append('<g class="c">' + "".join(f'<g transform="translate({n * W + a} {cy + b})">{cloud}</g>' for n in range(2) for a, b in ([(W * .55, 0), (W * .9, 22)])) + "</g>")
    legs = [pixels(L, px, T["ink"], T["neg"], bg) for L in LEGS]
    dy = ground + 2 - 22 * px
    o.append(f'<g transform="translate({dx} {dy})"><g class="j">{pixels(BODY, px, T["ink"], T["gold"], bg)}<g transform="translate(0 {18 * px})"><g class="a">{legs[0]}</g><g class="b">{legs[1]}</g></g></g></g>')
    css = f"""
.s{{animation:s {beat * k:.2f}s linear infinite}}.c{{animation:c 46s linear infinite}}.j{{animation:j {beat}s infinite}}
.a{{animation:f .26s steps(1) infinite}}.b{{animation:f .26s steps(1) -.13s infinite}}
@keyframes s{{to{{transform:translateX(-{loop}px)}}}}
@keyframes c{{to{{transform:translateX(-{W}px)}}}}
@keyframes j{{0%,24%{{transform:none;animation-timing-function:cubic-bezier(.2,.65,.45,1)}}50%{{transform:translateY(-{92 if not narrow else 84}px);animation-timing-function:cubic-bezier(.55,0,.8,.35)}}76%,100%{{transform:none}}}}
@keyframes f{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.s,.c,.j,.a,.b{{animation:none}}.b{{opacity:0}}}}
"""
    return svg(W, H, "A T-Rex in a tie jumping over the calls that went against me", f'<g>{"".join(o)}</g>', css)

# ---------------------------------------------------------------- README
def picture(name, alt, width="100%"):
    return (f'<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="img/{name}-narrow-dark.svg">'
            f'<source media="(max-width: 600px)" srcset="img/{name}-narrow-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="img/{name}-dark.svg">'
            f'<img src="img/{name}-light.svg" width="{width}" alt="{html.escape(alt, quote=True)}"></picture>')

TOOLS = [
    ("ledger", "marks every US call I make against the index, daily, including the bad ones"),
    ("covenant", "lets you pile debt on a company until something breaks"),
    ("redline", "diffs two filings, because a 10-K should have a `git diff`"),
    ("tenline", "shows ten years of any S&P 500 company, straight from its SEC filings"),
    ("tenor", "puts the US Treasury curve, its inversions and credit spreads on one page"),
    ("meridian", "adjusts fair value for the mood of the market, in four countries"),
    ("marketpulse", "runs a Monte Carlo on world indices in your browser"),
    ("abacus", "does DCFs, comps, options and bond maths without opening Excel"),
]

def issues(calls):
    """The misses: Holds that moved 15 points or more against the index, then losing calls that are closed."""
    holds = sorted((c for c in calls if c["rating"] == "HOLD" and abs(c["alpha"]) >= 15), key=lambda c: -abs(c["alpha"]))
    lost = sorted((c for c in calls if c["status"] == "closed" and (c.get("signed_alpha") or 0) < 0 and c.get("direction")), key=lambda c: c["signed_alpha"])
    out = []
    for c in (holds + lost)[:5]:
        when = f'{day(c["call_date"]):%B}'
        r, b = c["return_pct"], c["benchmark_return_pct"]
        if c["rating"] == "HOLD":
            line = f'Said Hold on {c["company"]} in {when}. It went {"up" if r > 0 else "down"} {abs(r):.0f}%.'
        else:
            line = f'Said {c["rating"].capitalize()} on {c["company"]} in {when}. It returned {signed(r)}% and the {c["benchmark"]} did {signed(b)}%.'
        later = sorted((x for x in calls if x["ticker"] == c["ticker"] and x["call_date"] > c["call_date"]), key=lambda x: x["call_date"])
        if later:
            n = later[0]
            line += f' Patched to {n["rating"].capitalize()} on {day(n["call_date"]).day} {day(n["call_date"]):%B}.'
        out.append(f"- `bug` {line}")
    return "\n".join(out)

def readme(calls, s, stamp):
    cur = {"USD": "$", "INR": "\u20b9"}
    us = [c for c in calls if c["market"] == "US"]
    live = sorted((c for c in us if c["status"] == "open"), key=lambda c: (c["call_date"], c["ticker"]), reverse=True)
    table = "\n".join(
        f'| [{c["company"]}]({SITE}/calls/{c["ticker"]}) | {c["rating"].capitalize()} | {cur[c["currency"]]}{c["target"]:,.0f} | '
        f'{cur[c["currency"]]}{c["price_at_call"]:,.2f} | {day(c["call_date"]).day} {day(c["call_date"]):%b %Y} |' for c in live)
    first = min(us, key=lambda c: c["call_date"])
    tools = "\n".join(f"- [`{n}`]({SITE}/{n}/) {d}" for n, d in TOOLS)
    return f"""<!-- Written by scripts/build.py from the Ledger's public data. Edit the script, not this file. -->

{picture("game", f"A T-Rex wearing a tie jumps over red candles, each one a call that went against me. High score {signed(s['best_call']['signed_alpha'])}, average {signed(s['avg_signed_alpha_pct'])}.")}

Pressing space won't help, it's an image. **[Play the real one]({SITE}/Trex-Game/)**, my T-Rex game from February 2021 and the oldest thing on this GitHub.

I'm Debjit. These days I value companies instead of dodging cacti. Each red candle up there is a call that has gone against me. `HI` is my best call and the number beside it is my average, both in points against the index.

I'm studying for a B.Com in Kolkata and for CFA Level I. My US ratings go up in public with the Excel model attached, and a script marks them every day whether I like it or not.

[Website]({SITE}) \u00b7 [Research]({SITE}/research) \u00b7 [M&A deals]({SITE}/deals) \u00b7 [LinkedIn](https://www.linkedin.com/in/debjit-mukherjee101/) \u00b7 [Email](mailto:debjit.mukherjee.office@gmail.com)

## Known issues

{issues(us)}

## Test results

**{s['directional_right']} of {s['directional_calls']} passing**, coverage {len({c["ticker"] for c in us})} US companies. A Buy passes by beating the index and a Reduce by trailing it. Closed calls average {signed(s['avg_signed_alpha_closed_pct'])} points and open ones {signed(s['avg_signed_alpha_open_pct'])}. Holds don't count, which is convenient given the list above.

{picture("calls", "One line for each US call with at least 15 trading days: the share price from the day it was published until the rating changed.")}

<details>
<summary>What I think right now</summary>
<br>

| Company | Rating | Fair value | Price at call | Published |
|:--|:--|--:|--:|--:|
{table}

</details>

## Things I built

{tools}
- [`ikaris`]({SITE}/ikaris/) sells perfume that doesn't exist, for a marketing assignment

## git log --reverse

```text
2021-02-08  add T-Rex
2021-05-27  add Geologist, a hammer and some rocks
2025        finish school, start B.Com
{first["call_date"]}  first public call: {first["rating"].capitalize()} {first["company"]} at {cur[first["currency"]]}{first["price_at_call"]:,.2f}
2026-07-12  add portfolio website
2026-09-04  open a perfume shop with no perfume
2026-12-03  T-Rex can duck now, only took nearly six years
```

<sub>AFK: football and Tae Kwon Do. This page rebuilds itself daily from the [Ledger]({SITE}/ledger/), last data {stamp}. My research is AI-powered, and every call is mine. Not investment advice.</sub>
"""

def load(path, name):
    if path:
        return json.loads(pathlib.Path(path).read_text())
    with urllib.request.urlopen(SRC + name, timeout=30) as r:
        return json.load(r)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--calls"); ap.add_argument("--summary"); a = ap.parse_args()
    data, s = load(a.calls, "calls.json"), load(a.summary, "summary.json")
    calls = [c for c in data["calls"] if c.get("return_pct") is not None]
    us = [c for c in calls if c["market"] == "US"]
    IMG.mkdir(exist_ok=True)
    for theme, T in THEMES.items():
        for narrow in (False, True):
            tag = ("narrow-" if narrow else "") + theme
            (IMG / f"game-{tag}.svg").write_text(game(us, s, T, narrow))
            (IMG / f"calls-{tag}.svg").write_text(ridges(us, T, narrow))
    (ROOT / "README.md").write_text(readme(calls, s, data["updated_at"]))
