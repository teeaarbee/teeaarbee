"""Generate the animated SVG assets for the teeaarbee profile README.

Usage: python3 scripts/generate_assets.py assets
Writes header/stats/footer/card SVGs in dark and light variants.
"""
import math
import os
import random
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "cards"), exist_ok=True)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Inter,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"

THEMES = {
    "dark": dict(
        panel="#0f141c", panel2="#151b26", track="#121822", line="#273142",
        text="#e6edf3", muted="#8b96a5", faint="#202836",
        amber="#ffb547", cyan="#4cc9f0", pink="#ff6b9a", green="#3ddc97",
        violet="#a594ff", red="#ff5a5a", clipfill="0.16", glow="0.55",
        sky1="#1b2a4a", sky2="#3b2f63", sun="#ffb547", hill1="#22304d", hill2="#2b3d5f",
    ),
    "light": dict(
        panel="#f7f8fa", panel2="#ffffff", track="#eef1f5", line="#d5dbe3",
        text="#1b1f24", muted="#5b6571", faint="#e3e8ee",
        amber="#c27400", cyan="#0b7fbf", pink="#c92d64", green="#14885a",
        violet="#6a4fd6", red="#d92d2d", clipfill="0.12", glow="0.35",
        sky1="#cfe3ff", sky2="#f6d6e8", sun="#f2a23a", hill1="#9fb6d9", hill2="#7f9bc6",
    ),
}

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)


# ---------------------------------------------------------------- header
def header(t, mode):
    W, H = 1200, 430
    x0, x1 = 104, 1168
    tw = x1 - x0
    D = 12  # playhead loop seconds
    css = [f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.fadeup{{opacity:0;animation:fadeup .9s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes fadeup{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}
.rec{{animation:blink 1.4s steps(1) infinite}}
@keyframes blink{{0%{{opacity:1}}50%{{opacity:.15}}}}
.ph{{animation:ph {D}s linear infinite}}
@keyframes ph{{from{{transform:translateX(0)}}to{{transform:translateX({tw}px)}}}}
.ff{{animation:ff 1s steps(25) infinite}} @keyframes ff{{to{{transform:translateY(-450px)}}}}
.s1{{animation:s1 10s steps(10) infinite}} @keyframes s1{{to{{transform:translateY(-180px)}}}}
.s10{{animation:s10 60s steps(6) infinite}} @keyframes s10{{to{{transform:translateY(-108px)}}}}
.word{{opacity:0;animation:word 15s infinite}}
@keyframes word{{0%{{opacity:0;transform:translateY(10px)}}3%{{opacity:1;transform:translateY(0)}}17%{{opacity:1;transform:translateY(0)}}20%{{opacity:0;transform:translateY(-10px)}}100%{{opacity:0}}}}
.cur{{animation:blink 1s steps(1) infinite}}
.wv{{transform-box:fill-box;transform-origin:center;animation:wv 1.2s ease-in-out infinite alternate}}
@keyframes wv{{from{{transform:scaleY(.35)}}to{{transform:scaleY(1)}}}}
.pan{{animation:pan 24s ease-in-out infinite alternate}}
@keyframes pan{{from{{transform:translateX(0)}}to{{transform:translateX(-60px)}}}}
.pan2{{animation:pan 16s ease-in-out infinite alternate-reverse}}
.sunb{{animation:sunb 6s ease-in-out infinite alternate}}
@keyframes sunb{{from{{transform:translateY(0)}}to{{transform:translateY(-6px)}}}}
"""]
    p = []
    p.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{t["panel"]}" stroke="{t["line"]}"/>')

    # top bar
    p.append(f'<line x1="1" y1="46" x2="{W-1}" y2="46" stroke="{t["line"]}"/>')
    p.append(f'<circle class="rec" cx="30" cy="24" r="6" fill="{t["red"]}"/>')
    p.append(f'<text x="44" y="29" class="mono" font-size="13" font-weight="700" fill="{t["red"]}" letter-spacing="1.5">REC</text>')
    p.append(f'<text x="86" y="29" class="mono" font-size="13" fill="{t["muted"]}">teeaarbee / edit-bay / main.prproj</text>')
    # timecode odometer at right
    tcx = W - 214
    cw = 9.1  # mono char width at 15px, forced with textLength
    p.append(f'<text x="{tcx}" y="29" class="mono" font-size="15" fill="{t["muted"]}">TC</text>')
    p.append(f'<text x="{tcx+28}" y="29" class="mono" font-size="15" font-weight="700" fill="{t["text"]}" textLength="{cw*6:.1f}" lengthAdjust="spacingAndGlyphs">01:24:</text>')

    def column(x, items, cls, step):
        cid = f"c{cls}"
        out = [f'<clipPath id="{cid}"><rect x="{x-1}" y="13" width="{cw*len(items[0])+3}" height="20"/></clipPath>']
        out.append(f'<g clip-path="url(#{cid})"><g class="{cls}">')
        for i, s in enumerate(items + [items[0]]):
            out.append(f'<text x="{x}" y="{29+i*step}" class="mono" font-size="15" font-weight="700" fill="{t["text"]}" textLength="{cw*len(s):.1f}" lengthAdjust="spacingAndGlyphs">{s}</text>')
        out.append("</g></g>")
        return "".join(out)

    sx = tcx + 28 + cw * 6
    p.append(column(sx, [str(i) for i in range(6)], "s10", 18))
    p.append(column(sx + cw, [str(i) for i in range(10)], "s1", 18))
    p.append(f'<text x="{sx+cw*2}" y="29" class="mono" font-size="15" font-weight="700" fill="{t["text"]}">:</text>')
    p.append(column(sx + cw * 3, [f"{i:02d}" for i in range(25)], "ff", 18))
    p.append(f'<text x="{W-24}" y="29" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">25p</text>')

    # title block
    p.append(f'<g class="fadeup"><text x="48" y="132" class="sans" font-size="60" font-weight="800" fill="{t["text"]}" letter-spacing="-1.5">Hi, I\'m TRB<tspan fill="{t["amber"]}">.</tspan></text></g>')
    p.append(f'<g class="fadeup" style="animation-delay:.25s"><text x="50" y="178" class="sans" font-size="21" fill="{t["muted"]}">I lead a video editing team and build the tools it runs on.</text></g>')
    p.append(f'<g class="fadeup" style="animation-delay:.5s"><text x="50" y="222" class="mono" font-size="15" fill="{t["amber"]}">&gt; now building:</text></g>')
    words = ["footage search", "scene clippers", "subtitle studios", "QC engines", "NAS pipelines"]
    for i, w in enumerate(words):
        p.append(f'<g class="word" style="animation-delay:{0.8 + i*3}s"><text x="196" y="222" class="mono" font-size="15" font-weight="700" fill="{t["text"]}">{escape(w)}<tspan class="cur" fill="{t["amber"]}"> _</tspan></text></g>')

    # program monitor (right)
    mx, my, mw, mh = 832, 66, 320, 180
    p.append(f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sky1"]}"/><stop offset="1" stop-color="{t["sky2"]}"/></linearGradient>'
             f'<clipPath id="mon"><rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="8"/></clipPath></defs>')
    p.append(f'<g clip-path="url(#mon)">')
    p.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="url(#sky)"/>')
    p.append(f'<g class="sunb"><circle cx="{mx+215}" cy="{my+92}" r="28" fill="{t["sun"]}" opacity=".9"/></g>')
    hill = lambda base, amp, ph: " ".join(f"{mx-10+i*8},{my+base+amp*math.sin(i*0.35+ph):.1f}" for i in range(0, 52))
    p.append(f'<g class="pan"><polygon points="{mx-10},{my+mh+10} {hill(118, 12, 0.3)} {mx+400},{my+mh+10}" fill="{t["hill2"]}"/></g>')
    p.append(f'<g class="pan2"><polygon points="{mx-10},{my+mh+10} {hill(140, 9, 2.1)} {mx+400},{my+mh+10}" fill="{t["hill1"]}"/></g>')
    # safe zones
    p.append(f'<rect x="{mx+16}" y="{my+9}" width="{mw-32}" height="{mh-18}" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-dasharray="4 4"/>')
    p.append(f'<rect x="{mx+32}" y="{my+18}" width="{mw-64}" height="{mh-36}" fill="none" stroke="#ffffff" stroke-opacity=".3" stroke-dasharray="2 5"/>')
    subs = ["find the shot.", "cut it clean.", "caption it.", "check it twice.", "ship it."]
    for i, s in enumerate(subs):
        p.append(f'<g class="word" style="animation-delay:{0.8 + i*3}s"><rect x="{mx+mw/2-len(s)*4.6-10}" y="{my+mh-42}" width="{len(s)*9.2+20}" height="24" rx="4" fill="#000" opacity=".55"/>'
                 f'<text x="{mx+mw/2}" y="{my+mh-25}" text-anchor="middle" class="sans" font-size="15" font-weight="600" fill="#fff">{s}</text></g>')
    p.append("</g>")
    p.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="8" fill="none" stroke="{t["line"]}"/>')
    p.append(f'<text x="{mx}" y="{my+mh+20}" class="mono" font-size="11" fill="{t["muted"]}">PROGRAM</text>')
    p.append(f'<text x="{mx+mw}" y="{my+mh+20}" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">1920 x 1080  |  fit</text>')

    # timeline
    ty = 282
    p.append(f'<rect x="20" y="{ty-8}" width="{W-40}" height="{H-ty-12}" rx="10" fill="{t["track"]}"/>')
    # ruler
    for i in range(0, tw + 1, 16):
        big = i % 134 == 0
        p.append(f'<line x1="{x0+i}" y1="{ty+(2 if big else 8)}" x2="{x0+i}" y2="{ty+14}" stroke="{t["muted"]}" stroke-opacity="{0.8 if big else 0.4}"/>')
    for k in range(0, 8):
        xx = x0 + k * 134
        sec = k * 5
        p.append(f'<text x="{xx+4}" y="{ty+10}" class="mono" font-size="9.5" fill="{t["muted"]}">00:00:{sec:02d}:00</text>')

    tracks = [
        ("V2", ty + 22, 26, [(0.03, 0.19, "titles", "violet"), (0.27, 0.46, "motion gfx", "pink"), (0.58, 0.77, "captions", "cyan"), (0.84, 0.98, "end card", "violet")]),
        ("V1", ty + 54, 32, [(0.0, 0.135, "ingest", "cyan"), (0.14, 0.305, "search", "green"), (0.31, 0.47, "clip", "amber"), (0.475, 0.63, "subtitle", "violet"), (0.635, 0.80, "qc", "pink"), (0.805, 1.0, "deliver", "green")]),
    ]
    rules = []
    n = 0
    for name, y, h, clips in tracks:
        p.append(f'<rect x="32" y="{y}" width="60" height="{h}" rx="5" fill="{t["panel2"]}" stroke="{t["line"]}"/>')
        p.append(f'<text x="62" y="{y+h/2+4.5}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{t["muted"]}">{name}</text>')
        for a, b, label, col in clips:
            cx, cwid = x0 + a * tw + 1, (b - a) * tw - 2
            c = t[col]
            p.append(f'<rect x="{cx:.1f}" y="{y}" width="{cwid:.1f}" height="{h}" rx="5" fill="{c}" fill-opacity="{t["clipfill"]}" stroke="{c}" stroke-opacity=".75"/>')
            n += 1
            A, B = a * 100, b * 100
            k1 = max(A, 0.01)
            k2 = min(A + 1.2, B)
            k3 = B
            k4 = min(B + 2.5, 99.99)
            frames = f"0%{{opacity:{t['glow'] if A == 0 else 0}}}"
            if A > 0:
                frames += f"{k1:.2f}%{{opacity:0}}"
            frames += f"{k2:.2f}%{{opacity:{t['glow']}}}{k3:.2f}%{{opacity:{t['glow']}}}{k4:.2f}%{{opacity:0}}100%{{opacity:0}}"
            rules.append(f"@keyframes h{n}{{{frames}}} .h{n}{{opacity:0;animation:h{n} {D}s linear infinite}}")
            p.append(f'<rect class="h{n}" x="{cx:.1f}" y="{y}" width="{cwid:.1f}" height="{h}" rx="5" fill="{c}"/>')
            p.append(f'<rect x="{cx:.1f}" y="{y}" width="4" height="{h}" rx="2" fill="{c}"/>')
            p.append(f'<text x="{cx+12:.1f}" y="{y+h/2+4.5}" class="sans" font-size="12.5" font-weight="650" fill="{t["text"]}">{label}</text>')
    css.extend(rules)

    # audio track
    ay, ah = ty + 94, 40
    p.append(f'<rect x="32" y="{ay}" width="60" height="{ah}" rx="5" fill="{t["panel2"]}" stroke="{t["line"]}"/>')
    p.append(f'<text x="62" y="{ay+ah/2+4.5}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{t["muted"]}">A1</text>')
    p.append(f'<rect x="{x0+1}" y="{ay}" width="{tw-2}" height="{ah}" rx="5" fill="{t["green"]}" fill-opacity="{t["clipfill"]}" stroke="{t["green"]}" stroke-opacity=".5"/>')
    rnd = random.Random(7)
    durs = [0.9, 1.1, 1.35, 1.6]
    for i in range(0, tw - 12, 6):
        env = 0.35 + 0.65 * abs(math.sin(i / 70.0)) * (0.6 + 0.4 * abs(math.cos(i / 23.0)))
        hh = max(4, (ah - 10) * env * (0.55 + 0.45 * rnd.random()))
        d = durs[(i // 6) % 4]
        delay = -rnd.random() * 2
        p.append(f'<rect class="wv" style="animation-duration:{d}s;animation-delay:{delay:.2f}s" x="{x0+8+i}" y="{ay+ah/2-hh/2:.1f}" width="3" height="{hh:.1f}" rx="1.5" fill="{t["green"]}" fill-opacity=".85"/>')

    # playhead
    p.append(f'<g class="ph"><g transform="translate({x0},0)">'
             f'<rect x="-3" y="{ty-4}" width="6" height="{ay+ah-ty+8}" fill="{t["amber"]}" opacity=".18"/>'
             f'<line x1="0" y1="{ty-2}" x2="0" y2="{ay+ah+4}" stroke="{t["amber"]}" stroke-width="2"/>'
             f'<path d="M-8,{ty-8} h16 v8 l-8,8 l-8,-8z" fill="{t["amber"]}"/></g></g>')

    style = "<style>" + "".join(css) + REDUCED + "</style>"
    title = "TRB: I lead a video editing team and build the tools it runs on."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">'
            f"<title>{escape(title)}</title>{style}" + "".join(p) + "</svg>")


# ---------------------------------------------------------------- stats
STATS = [
    ("114", "repositories", "amber"),
    ("5,596", "commits across them", "cyan"),
    ("2,146", "commits in the last 90 days", "green"),
    ("47", "repos shipped to in 90 days", "pink"),
]
LANGS = [("Python", 41.5, "#3572A5"), ("TypeScript", 30.9, "#3178c6"), ("JavaScript", 15.1, "#f1e05a"),
         ("HTML", 7.0, "#e34c26"), ("CSS", 3.3, "#663399"), ("Other", 2.2, "#8b949e")]


def stats(t, mode):
    W, H = 900, 262
    css = [f""".sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.tile{{opacity:0;animation:fadeup .8s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes fadeup{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
.seg{{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);animation:grow .9s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
.scan{{animation:scan 5s linear infinite}} @keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX(864px)}}}}
"""]
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{t["panel"]}" stroke="{t["line"]}"/>']
    tw_, gap, x = 201, 14, 20
    for i, (num, label, col) in enumerate(STATS):
        xx = x + i * (tw_ + gap)
        p.append(f'<g class="tile" style="animation-delay:{i*0.12:.2f}s">'
                 f'<rect x="{xx}" y="20" width="{tw_}" height="112" rx="12" fill="{t["panel2"]}" stroke="{t["line"]}"/>'
                 f'<rect x="{xx+18}" y="34" width="26" height="4" rx="2" fill="{t[col]}"/>'
                 f'<text x="{xx+18}" y="88" class="sans" font-size="40" font-weight="800" fill="{t["text"]}" letter-spacing="-1">{num}</text>'
                 f'<text x="{xx+18}" y="114" class="sans" font-size="13.5" fill="{t["muted"]}">{escape(label)}</text></g>')
    p.append(f'<text x="20" y="166" class="mono" font-size="12" fill="{t["muted"]}">LANGUAGES BY CODE SIZE</text>')
    bx, bw, by = 20, 860, 178
    p.append(f'<defs><clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7"/></clipPath></defs>')
    p.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="14" rx="7" fill="{t["faint"]}"/>')
    p.append('<g clip-path="url(#bar)">')
    cx = bx
    for i, (name, pct, col) in enumerate(LANGS):
        w = bw * pct / 100
        p.append(f'<rect class="seg" style="animation-delay:{0.4+i*0.12:.2f}s" x="{cx:.1f}" y="{by}" width="{w+0.6:.1f}" height="14" fill="{col}"/>')
        cx += w
    p.append(f'<g class="scan"><rect x="{bx-40}" y="{by}" width="40" height="14" fill="#ffffff" opacity=".22"/></g>')
    p.append("</g>")
    lx = 20
    for name, pct, col in LANGS:
        label = f"{name} {pct}%"
        p.append(f'<circle cx="{lx+5}" cy="{by+38}" r="5" fill="{col}"/>'
                 f'<text x="{lx+16}" y="{by+42.5}" class="sans" font-size="13" fill="{t["text"]}">{name} <tspan fill="{t["muted"]}">{pct}%</tspan></text>')
        lx += 860 / len(LANGS)
    p.append(f'<text x="{W-20}" y="{H-14}" text-anchor="end" class="mono" font-size="11" fill="{t["muted"]}">snapshot 12 Dec 2026, private repos included, archived repos and forks left out</text>')
    style = "<style>" + "".join(css) + REDUCED + "</style>"
    desc = "114 repositories, 5,596 commits, 2,146 commits in the last 90 days, 47 repos shipped to in 90 days. Languages: Python 41.5%, TypeScript 30.9%, JavaScript 15.1%, HTML 7%, CSS 3.3%."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(desc)}">'
            f"<title>{escape(desc)}</title>{style}" + "".join(p) + "</svg>")


# ---------------------------------------------------------------- activity
import datetime, json
WEEKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "weekly.json")))
END = datetime.date(2026, 12, 12)


def activity(t, mode):
    W, H = 900, 210
    n = len(WEEKS)
    x0, x1, cy, amp = 28, 872, 112, 62
    pitch = (x1 - x0) / n
    bw = pitch * 0.62
    mx = max(WEEKS)
    css = f""".sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.bar{{transform-box:fill-box;transform-origin:center;transform:scaleY(0);animation:bar .7s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes bar{{to{{transform:scaleY(1)}}}}
.sweep{{animation:sweep 9s linear infinite}} @keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({x1-x0}px)}}}}
.tag{{opacity:0;animation:tag .6s ease forwards 2.2s}} @keyframes tag{{to{{opacity:1}}}}
"""
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{t["panel"]}" stroke="{t["line"]}"/>',
         f'<defs><linearGradient id="wg" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0"><stop offset="0" stop-color="{t["cyan"]}"/><stop offset=".6" stop-color="{t["green"]}"/><stop offset="1" stop-color="{t["amber"]}"/></linearGradient></defs>',
         f'<text x="{x0}" y="32" class="mono" font-size="12" fill="{t["muted"]}">COMMITS PER WEEK, LAST 26 WEEKS <tspan opacity=".7">(bar height on a square root scale)</tspan></text>',
         f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{t["line"]}"/>']
    for i, v in enumerate(WEEKS):
        h = max(3, 2 * amp * (v / mx) ** 0.5)
        x = x0 + i * pitch + (pitch - bw) / 2
        p.append(f'<rect class="bar" style="animation-delay:{0.2 + i*0.05:.2f}s" x="{x:.1f}" y="{cy-h/2:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="{min(bw/2,5):.1f}" fill="url(#wg)" fill-opacity=".9"><title>{v} commits</title></rect>')
    # month labels
    start = END - datetime.timedelta(days=7 * n)
    seen = set()
    for i in range(n):
        d = start + datetime.timedelta(days=7 * i + 3)
        key = (d.year, d.month)
        if key in seen:
            continue
        seen.add(key)
        x = x0 + i * pitch + pitch / 2
        p.append(f'<text x="{x:.1f}" y="{H-20}" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">{d.strftime("%b").upper()}</text>')
    pk = WEEKS.index(mx)
    px = x0 + pk * pitch + pitch / 2
    p.append(f'<g class="tag"><text x="{px-14:.1f}" y="34" text-anchor="end" class="sans" font-size="13" font-weight="700" fill="{t["text"]}">{mx} commits <tspan font-weight="400" fill="{t["muted"]}">in the busiest week</tspan></text>'
             f'<line x1="{px-8:.1f}" y1="30" x2="{px:.1f}" y2="{cy-amp-4:.1f}" stroke="{t["muted"]}" stroke-dasharray="2 3"/></g>')
    p.append(f'<g class="sweep"><line x1="{x0}" y1="{cy-amp-10}" x2="{x0}" y2="{cy+amp+10}" stroke="{t["amber"]}" stroke-width="2" opacity=".8"/><rect x="{x0-14}" y="{cy-amp-10}" width="14" height="{2*amp+20}" fill="{t["amber"]}" opacity=".08"/></g>')
    style = "<style>" + css + REDUCED + "</style>"
    lab = f"Commits per week over the last 26 weeks, from {WEEKS[0]} to {WEEKS[-1]}, busiest week {mx} commits."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(lab)}">'
            f"<title>{escape(lab)}</title>{style}" + "".join(p) + "</svg>")


# ---------------------------------------------------------------- cards
CARDS = [
    ("font-grab", "Font Grab", "adobe-font-extractor", "violet", "Python", "#3572A5",
     "Type a font's name, get its .otf or .ttf. Finds Adobe Fonts hidden under numeric names plus system fonts, and copies them out with readable names.",
     "Python  /  zero dependencies  /  macOS + Windows"),
    ("bulk-rename", "Bulk Rename", "bulk-rename", "amber", "HTML", "#e34c26",
     "Rename a whole folder of footage in the browser so Premiere Pro can relink it. Stackable rules, conflict checks and undo, all in one HTML file.",
     "HTML  /  vanilla JS  /  File System Access API"),
    ("jellyfin", "Jellyfin Frame Tools", "jellyfin-screenshot-frame-navigation", "cyan", "JavaScript", "#f1e05a",
     "Full resolution frame grabs, frame by frame stepping and quality badges for the Jellyfin web player. Made for pulling reference shots.",
     "JavaScript  /  Python helper  /  ffmpeg"),
    ("orbwatch", "OrbWatch", "orbwatch", "green", "Swift", "#F05138",
     "A native macOS dashboard that shows Docker containers and launchd services in one live table, with CPU, memory, network and sparklines.",
     "Swift  /  SwiftUI  /  Command Line Tools build"),
    ("audio-swapper", "Audio Track Swapper", "video-audio-channel-changer", "pink", "Python", "#3572A5",
     "Drag audio tracks like cards to reorder them or set the default in multi-audio videos. Lossless, so a whole season takes seconds.",
     "Python  /  PySide6  /  ffmpeg"),
    ("lauki", "Panchayat Lauki", "panchayat-lauki", "green", "HTML", "#e34c26",
     "A face-filter browser game: open your mouth at the right moment to chop a bottle gourd into five. Records vertical clips for Reels.",
     "JavaScript  /  MediaPipe  /  Canvas  /  Workers"),
]


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def card(t, mode, c, idx):
    slug, title, repo, col, lang, lcol, desc, stack = c
    W, H = 420, 190
    css = f""".sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.run{{animation:run 7s linear infinite}} @keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX({W-40}px)}}}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}} @keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
"""
    a = t[col]
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}"/>',
         f'<rect x="1" y="22" width="4" height="46" rx="2" fill="{a}"/>',
         f'<text x="24" y="46" class="sans" font-size="19" font-weight="750" fill="{t["text"]}">{escape(title)}</text>',
         f'<text x="24" y="66" class="mono" font-size="11.5" fill="{t["muted"]}">teeaarbee/{escape(repo)}</text>',
         f'<circle class="pulse" cx="{W-90}" cy="40" r="5" fill="{lcol}"/>',
         f'<text x="{W-80}" y="44.5" class="sans" font-size="12" fill="{t["muted"]}">{lang}</text>']
    lines = wrap(desc, 54)
    assert len(lines) <= 3, (title, lines)
    for i, line in enumerate(lines):
        p.append(f'<text x="24" y="{94+i*19}" class="sans" font-size="13.2" fill="{t["text"]}" fill-opacity=".86">{escape(line)}</text>')
    p.append(f'<text x="24" y="{H-22}" class="mono" font-size="11.2" fill="{a}">{escape(stack)}</text>')
    p.append(f'<line x1="20" y1="{H-8}" x2="{W-20}" y2="{H-8}" stroke="{t["faint"]}" stroke-width="2" stroke-linecap="round"/>')
    p.append(f'<g class="run" style="animation-delay:-{idx*1.1:.1f}s"><rect x="20" y="{H-10}" width="2" height="6" fill="{a}"/><rect x="-30" y="{H-9}" width="52" height="2" fill="{a}" opacity=".5"/></g>')
    style = "<style>" + css + REDUCED + "</style>"
    lab = f"{title} ({repo}): {desc} Stack: {stack.replace('  /  ', ', ')}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(lab)}">'
            f"<title>{escape(lab)}</title>{style}" + "".join(p) + "</svg>")


# ---------------------------------------------------------------- footer
def footer(t, mode):
    W, H = 1200, 110
    css = f""".sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.roll{{animation:roll 6s linear infinite}} @keyframes roll{{from{{transform:translateX(0)}}to{{transform:translateX(-48px)}}}}
.fadein{{opacity:0;animation:fi 2s ease forwards .3s}} @keyframes fi{{to{{opacity:1}}}}
"""
    p = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{t["panel"]}" stroke="{t["line"]}"/>',
         '<defs><clipPath id="fc"><rect x="1" y="1" width="1198" height="108" rx="14"/></clipPath></defs><g clip-path="url(#fc)">']
    for y in (10, 88):
        p.append(f'<rect x="0" y="{y-4}" width="{W}" height="20" fill="{t["track"]}"/>')
        p.append('<g class="roll">' + "".join(
            f'<rect x="{x}" y="{y}" width="18" height="12" rx="3" fill="{t["faint"]}" stroke="{t["line"]}"/>' for x in range(8, W + 60, 48)) + "</g>")
    p.append("</g>")
    p.append(f'<g class="fadein"><text x="{W/2}" y="61" text-anchor="middle" class="sans" font-size="20" font-weight="700" fill="{t["text"]}">That\'s a wrap<tspan fill="{t["amber"]}">.</tspan> <tspan font-weight="400" fill="{t["muted"]}">Thanks for watching till the end credits.</tspan></text></g>')
    style = "<style>" + css + REDUCED + "</style>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="That is a wrap. Thanks for watching till the end credits.">'
            f"<title>That's a wrap</title>{style}" + "".join(p) + "</svg>")


for mode, t in THEMES.items():
    write(f"header-{mode}.svg", header(t, mode))
    write(f"stats-{mode}.svg", stats(t, mode))
    write(f"activity-{mode}.svg", activity(t, mode))
    write(f"footer-{mode}.svg", footer(t, mode))
    for i, c in enumerate(CARDS):
        write(f"cards/{c[0]}-{mode}.svg", card(t, mode, c, i))
print("ok")
