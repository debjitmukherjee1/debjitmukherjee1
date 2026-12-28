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
FACES = {"serif": _face("Newsreader.ttf"), "sans": _face("Geist.ttf")}
AXES = {"serif": {"opsz": 72, "wght": 400}, "sans": {"wght": 400}, "bold": {"wght": 600}}

def text(s, x, y, size, fill, font="sans", anchor="start", track=0.0):
    f = hb.Font(FACES["serif" if font == "serif" else "sans"])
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

# ---------------------------------------------------------------- hero: headline and one line per call
HERO_CSS = """
.l{fill:none;stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round;stroke-dasharray:1;animation:d 2.2s cubic-bezier(.3,.1,.2,1) both}
.e{animation:f .5s ease-out both}
@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes f{from{opacity:0}to{opacity:1}}
@media (prefers-reduced-motion:reduce){.l,.e{animation:none}}
"""
def hero(calls, T, narrow):
    rows = sorted((c for c in calls if len(c["series"]) >= MIN_DAYS), key=lambda c: (c["call_date"], c["ticker"]))
    W = 440 if narrow else 880
    size = 43 if narrow else 62
    heads = ["I rate large caps", "in public, and", "keep the score."] if narrow else ["I rate large caps in public,", "and keep the score."]
    o, y = [], size
    for i, h in enumerate(heads):
        last = i == len(heads) - 1
        o.append(text(h, 0, y, size, T["mute"] if last else T["ink"], "serif", track=-0.6))
        y += size * 1.08
    fs = 13
    gap = 27
    top = y + (4 if narrow else 14)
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
        dl = 0.09 * i
        o.append(f'<path class="l" pathLength="1" style="animation-delay:{dl:.2f}s" stroke="{col}" d="M' + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + '"/>')
        o.append(f'<g class="e" style="animation-delay:{dl + 1.9:.2f}s"><circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.6" fill="{col}"/>'
                 + text(signed(ret) + "%", W, base + 4, fs, T["ink"], anchor="end") + "</g>")
    return svg(W, round(end + 26), "I rate large caps in public, and keep the score. Share price since each US call.", "".join(o), HERO_CSS)

# ---------------------------------------------------------------- record: every directional call, worst to best
def record(calls, s, T, narrow):
    W = 440 if narrow else 880
    o = []
    big = 92 if narrow else 108
    o.append(text(signed(s["avg_signed_alpha_pct"]), 0, big * .8, big, T["ink"], "serif", track=-2))
    note = ["points a call ahead of the index,", f'on average, across {s["directional_calls"]} Buy,', "Accumulate and Reduce calls"]
    x, y = (0, big * .8 + 30) if narrow else (300, 34)
    for ln in note:
        o.append(text(ln, x, y, 16, T["mute"])); y += 22
    facts = [(f'{s["directional_right"]} of {s["directional_calls"]}', "moved my way"),
             (signed(s["avg_signed_alpha_closed_pct"]), f'{s["directional_closed_calls"]} closed calls'),
             (signed(s["avg_signed_alpha_open_pct"]), f'{s["directional_open_calls"]} open calls')]
    fy = y + 22 if narrow else 34
    for i, (a, b) in enumerate(facts):
        fx = i * 150 if narrow else 550 + i * 118
        o.append(text(a, fx, fy, 24, T["ink"], "serif")); o.append(text(b, fx, fy + 20, 12.5, T["mute"]))
    d = sorted((c for c in calls if c.get("direction")), key=lambda c: c["signed_alpha"])
    k, step = 3.4, W / len(d)
    zero = (fy + 50 if narrow else 118) + max(c["signed_alpha"] for c in d) * k
    low = min(0, min(c["signed_alpha"] for c in d)) * k
    bw = min(26, step * .62)
    for i, c in enumerate(d):
        v = c["signed_alpha"]; h = max(1.5, abs(v) * k); cx = step * (i + .5)
        col = T["pos"] if v > 0 else T["neg"] if v < 0 else T["hold"]
        yy = zero - h if v > 0 else zero
        o.append(f'<rect x="{cx - bw / 2:.1f}" y="{yy:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{col}"/>')
        ty = zero - low + 20
        lab = text(c["ticker"], 0, 0, 11, T["mute"], anchor="end" if narrow else "middle")
        o.append(f'<g transform="translate({cx + (4 if narrow else 0):.1f} {ty - (6 if narrow else 0):.1f}){" rotate(-90)" if narrow else ""}">{lab}</g>')
        if abs(v) >= 5 or not narrow:
            o.append(text(signed(v, 0 if narrow else 1), cx, (yy - 6) if v > 0 else zero - 6, 10.5 if narrow else 11.5, T["ink"], anchor="middle"))
    o.append(f'<path d="M0 {zero:.1f}H{W}" stroke="{T["line"]}" stroke-width="1"/>')
    H = zero - low + (54 if narrow else 28)
    return svg(W, round(H), "Call record against the index", "".join(o))

# ---------------------------------------------------------------- tool cards
TOOLS = [
    ("ledger", "Ledger", "Every call I publish, scored daily", "against its index"),
    ("meridian", "Meridian", "Fair value adjusted for market mood,", "across four markets"),
    ("tenline", "Tenline", "Ten years of any S&P 500 company,", "straight from its SEC filings"),
    ("tenor", "Tenor", "The US Treasury curve, inversions", "and credit spreads"),
    ("covenant", "Covenant", "Build a company\u2019s debt stack,", "then stress it until it breaks"),
    ("redline", "Redline", "What changed between two filings,", "sentence by sentence"),
    ("marketpulse", "MarketPulse", "World indices with a Monte Carlo", "simulator and risk tools"),
    ("abacus", "Abacus", "DCF, comps, options and bond", "maths in the browser"),
]
def glyph(k, T):
    """A 56 x 56 line drawing for each tool."""
    i, m, g, p, n = T["ink"], T["mute"], T["gold"], T["pos"], T["neg"]
    L = lambda d, c=i, w=2, x="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
    return {
        "ledger": L("M4 30H52", m, 1.5) + "".join(f'<rect x="{6 + 10 * j}" y="{30 - h if h > 0 else 30}" width="6" height="{abs(h)}" rx="1" fill="{p if h > 0 else n}"/>' for j, h in enumerate([-14, -6, 8, 16, 25])),
        "meridian": L("M28 4A24 24 0 1 0 28 52A24 24 0 1 0 28 4M4 28H52", m, 1.5) + L("M28 4C14 16 14 40 28 52C42 40 42 16 28 4") + L("M28 4V52", g),
        "tenline": "".join(L(f"M4 {6 + j * 5}H{52 - (j * 17) % 23}", g if j == 3 else (i if j % 3 == 0 else m), 2) for j in range(10)),
        "tenor": L("M4 50H52M4 50V6", m, 1.5) + L("M6 20C14 36 20 38 28 30S42 16 52 14") + L("M6 40C18 26 34 22 52 20", g, 1.5, 'stroke-dasharray="2 4"'),
        "covenant": "".join(f'<rect x="{6 + j * 4}" y="{40 - j * 12}" width="{44 - j * 8}" height="9" rx="1.5" fill="none" stroke="{c}" stroke-width="2"/>' for j, c in enumerate([i, i, m, n])),
        "redline": L("M4 10H50M4 34H52M4 46H34", m) + L("M4 22H44", n) + L("M10 26L38 18", n, 1.5),
        "marketpulse": L("M4 28C14 26 18 22 24 24", i) + "".join(L(f"M24 24C34 {24 + a / 3:.0f} 42 {24 + a * .7:.0f} 52 {24 + a}", c, 1.5) for a, c in [(-19, m), (-10, p), (0, g), (13, m), (27, n)]),
        "abacus": L("M6 6V50M50 6V50", i) + "".join(L(f"M6 {yy}H50", m, 1.5) for yy in (15, 28, 41)) + "".join(f'<circle cx="{a}" cy="{b}" r="4.4" fill="{c}"/>' for a, b, c in [(15, 15, i), (25, 15, i), (42, 15, g), (15, 28, i), (33, 28, i), (42, 28, i), (24, 41, g), (33, 41, i), (42, 41, i)]),
    }[k]
def card(t, T, narrow):
    k, name, a, b = t
    W, H = (210, 92) if narrow else (430, 112)
    s = 38 / 56 if narrow else 1
    o = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="{T["line"]}"/>']
    if narrow:
        o += [f'<g transform="translate(16 14) scale({s:.3f})">{glyph(k, T)}</g>', text(name, 16, 76, 21, T["ink"], "serif")]
    else:
        o += [f'<g transform="translate(24 28)">{glyph(k, T)}</g>', text(name, 104, 42, 25, T["ink"], "serif"),
              text(a, 104, 67, 14.5, T["mute"]), text(b, 104, 87, 14.5, T["mute"])]
    return svg(W, H, f"{name}: {a} {b}", "".join(o))

# ---------------------------------------------------------------- README
def picture(name, alt, width="100%"):
    return (f'<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="img/{name}-narrow-dark.svg">'
            f'<source media="(max-width: 600px)" srcset="img/{name}-narrow-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="img/{name}-dark.svg">'
            f'<img src="img/{name}-light.svg" width="{width}" alt="{html.escape(alt, quote=True)}"></picture>')

def readme(calls, s, stamp):
    cur = {"USD": "$", "INR": "\u20b9"}
    live = sorted((c for c in calls if c["status"] == "open"), key=lambda c: (c["call_date"], c["ticker"]), reverse=True)
    table = "\n".join(
        f'| [{c["company"]}]({SITE}/calls/{c["ticker"]}) | {c["rating"].capitalize()} | {cur[c["currency"]]}{c["target"]:,.0f} | '
        f'{cur[c["currency"]]}{c["price_at_call"]:,.2f} | {day(c["call_date"]).day} {day(c["call_date"]):%b %Y} |' for c in live if c["market"] == "US")
    tools = "\n".join(f'<a href="{SITE}/{t[0]}/">{picture("tool-" + t[0], f"{t[1]}: {t[2]} {t[3]}", "49%")}</a>' for t in TOOLS)
    return f"""<!-- Written by scripts/build.py from the Ledger's public data. Edit the script, not this file. -->

{picture("hero", "I rate large caps in public, and keep the score. One line for each of my US calls, showing the share price since the day I published it.")}

Each line is one of my US calls: the share price from the day I published it until I changed the rating, or until the latest close. Calls join the chart after {MIN_DAYS} trading days.

**[debjitmukherjee.com]({SITE})** · [Research]({SITE}/research) · [M&A deals]({SITE}/deals) · [How I set a fair value]({SITE}/method) · [LinkedIn](https://www.linkedin.com/in/debjit-mukherjee101/) · [Email](mailto:debjit.mukherjee.office@gmail.com)

I'm a B.Com (Honours & Research) student at Amity University Kolkata and a CFA Level I candidate. I publish equity research with the Excel model attached, and build the tools I use to do it.

## The record

{picture("record", f"Average call alpha {signed(s['avg_signed_alpha_pct'])} points across {s['directional_calls']} directional calls; {s['directional_right']} of {s['directional_calls']} moved the way I said.")}

Return minus the index, with the sign flipped for a Reduce. Holds have no direction, so they are left out. Targets are 12-month and the first call was in {min(day(c["call_date"]) for c in calls):%B %Y}, so it is early. [See every call]({SITE}/ledger/).

<details>
<summary><b>Current US ratings</b></summary>
<br>

| Company | Rating | Fair value | Price at call | Published |
|:--|:--|--:|--:|--:|
{table}

</details>

## Tools I built

{tools}

<sub>Prices and scores refresh daily from the Ledger. Last data: {stamp}. My research is AI-powered, and every call is mine. Not investment advice.</sub>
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
            (IMG / f"hero-{tag}.svg").write_text(hero(us, T, narrow))
            (IMG / f"record-{tag}.svg").write_text(record(calls, s, T, narrow))
            for t in TOOLS:
                (IMG / f"tool-{t[0]}-{tag}.svg").write_text(card(t, T, narrow))
    (ROOT / "README.md").write_text(readme(calls, s, data["updated_at"]))
