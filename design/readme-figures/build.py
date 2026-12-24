"""Editorial SVG system for the QuietFrame README.

Swiss-grid layout, one grotesk (Inter Tight) and one mono (JetBrains Mono),
paper / ink / signal orange. Fonts are subset per file and embedded, so the
figures look the same on every machine. Motion stops under
prefers-reduced-motion and every file has a meaningful still frame.
"""
import base64, io, json, math, pathlib, re
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/svg"
# Quoted prompts come from the shared scene file, never from literals here:
# tests/test_figure_scenes.py checks them against the guidance engine.
SCENES = {s["id"]: s for s in json.loads((ROOT / "design/scenes.json").read_text())["scenes"]}


def quoted(scene_id):
    """(confidence, spoken message) for a scene in design/scenes.json."""
    scene = SCENES[scene_id]
    return scene["observation"]["confidence"], scene["expected_message"]
import os
FONTS = pathlib.Path(os.environ.get("QF_FONTS", "fonts"))
FACES = {
    "D": FONTS / "fontsource-inter-tight-5.3.1/files/inter-tight-latin-800-normal.woff2",
    "B": FONTS / "fontsource-inter-tight-5.3.1/files/inter-tight-latin-400-normal.woff2",
    "M": FONTS / "fontsource-jetbrains-mono-5.3.1/files/jetbrains-mono-latin-400-normal.woff2",
}
PAPER, INK, GREY, RULE, ORANGE, SOFT = "#F3F2EE", "#0E0E0E", "#76746E", "#D3D1CA", "#FF4F00", "#E7E5DF"


def font_css(text: str) -> str:
    chars = set(text) | set(" .,0123456789")
    css = []
    for key, path in FACES.items():
        f = TTFont(path)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "tnum"]
        sub = subset.Subsetter(opts)
        sub.populate(text="".join(chars))
        sub.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        css.append(f"@font-face{{font-family:QF{key};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")
    return "".join(css)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def T(x, y, s, size=18, w="B", fill=INK, anchor="start", extra=""):
    ls = {"D": -0.035, "B": -0.005, "M": 0}[w] * size
    return (f'<text x="{x}" y="{y}" font-family="QF{w}, Helvetica, Arial, sans-serif" font-size="{size}" '
            f'letter-spacing="{ls:.2f}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def svg(name, w, h, title, desc, style, body, bg=PAPER):
    visible = re.sub(r"<[^>]+>", " ", body)
    css = font_css(visible + title)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
           f'<title id="t">{esc(title)}</title>\n<desc id="d">{esc(desc)}</desc>\n'
           f'<style>{css}{style}@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}</style>\n'
           f'<rect width="{w}" height="{h}" fill="{bg}"/>\n{body}\n</svg>\n')
    (OUT / name).write_text(doc)
    print(f"{name:24s} {len(doc)/1024:6.1f} KB")


def header(fig, title, sub, w=1200):
    return (T(56, 64, f"Fig. {fig}", 15, "M", GREY) +
            T(56, 108, title, 38, "D") +
            T(56, 142, sub, 18, "B", GREY) +
            f'<line x1="56" y1="168" x2="{w-56}" y2="168" stroke="{INK}" stroke-width="1.5"/>')


def footer(y, left, right="QuietFrame", w=1200):
    return (f'<line x1="56" y1="{y-26}" x2="{w-56}" y2="{y-26}" stroke="{RULE}" stroke-width="1"/>' +
            T(56, y, left, 13, "M", GREY) + T(w - 56, y, right, 13, "M", GREY, "end"))


def jpeg_uri(path, width):
    im = Image.open(path).convert("RGB")
    im.thumbnail((width, width))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


# ------------------------------------------------------------------ cover
def cover():
    W, H = 1200, 760
    uri, (iw, ih) = jpeg_uri(ROOT / "assets/renders/01_hero.jpg", 1100)
    px, py, pw, ph = 620, 262, 524, 390
    # cover-fit the photo into the panel
    scale = max(pw / iw, ph / ih)
    dw, dh = iw * scale, ih * scale
    dx, dy = px - (dw - pw) / 2, py - (dh - ph) / 2
    stats = [("< US$35", "to build one pair", "US$32.29 itemised"),
             ("0.70", "confidence gate", "below it: “uncertain”"),
             ("9 of 64", "still wearing it", "the number we steer by")]
    cols = "".join(
        T(56 + i * 184, 642, a, 34, "D") + T(56 + i * 184, 668, b, 15, "B") + T(56 + i * 184, 688, c, 13, "M", GREY)
        for i, (a, b, c) in enumerate(stats))
    ticks = "".join(f'<line x1="{56 + i*184}" y1="600" x2="{56 + i*184 + 160}" y2="600" stroke="{INK}" stroke-width="1.5"/>' for i in range(3))
    style = (".scan{animation:scan 6s cubic-bezier(.6,0,.4,1) infinite}"
             f"@keyframes scan{{0%{{transform:translateY(0)}}50%{{transform:translateY({ph-2}px)}}100%{{transform:translateY(0)}}}}"
             ".blink{animation:blink 1.6s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
    body = (
        T(56, 48, "Open-source AI glasses · research prototype", 14, "M", GREY) +
        T(W - 56, 48, "Apache-2.0 · OSHWA US002879", 14, "M", GREY, "end") +
        f'<line x1="56" y1="64" x2="{W-56}" y2="64" stroke="{INK}" stroke-width="1.5"/>' +
        T(48, 222, "QuietFrame", 206, "D") +
        f'<line x1="56" y1="240" x2="{W-56}" y2="240" stroke="{INK}" stroke-width="5"/>' +
        T(56, 318, "Stay silent,", 62, "D") +
        T(56, 382, "or say you’re", 62, "D") +
        T(56, 446, "unsure.", 62, "D") +
        f'<rect class="blink" x="282" y="404" width="12" height="44" fill="{ORANGE}"/>' +
        T(56, 500, "Glasses for blind and low-vision people that speak", 19) +
        T(56, 526, "only when they are sure enough, and say so when", 19) +
        T(56, 552, "they are not. Plus a memory app with the same rule.", 19) +
        ticks + cols +
        f'<clipPath id="ph"><rect x="{px}" y="{py}" width="{pw}" height="{ph}"/></clipPath>' +
        f'<g clip-path="url(#ph)"><image href="{uri}" x="{dx:.0f}" y="{dy:.0f}" width="{dw:.0f}" height="{dh:.0f}" preserveAspectRatio="none"/>'
        f'<g class="scan"><rect x="{px}" y="{py}" width="{pw}" height="2" fill="{ORANGE}"/>'
        f'<rect x="{px}" y="{py-40}" width="{pw}" height="40" fill="{ORANGE}" opacity="0.10"/></g></g>' +
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{INK}" stroke-width="1.5"/>' +
        T(px, py + ph + 24, "v0.4 enclosure · Blender render, not a photograph", 13, "M", GREY) +
        footer(H - 28, "20 units donated · 64 users · 85 survey responses, published in full", "github.com/DresdenGman/QuietFrame")
    )
    svg("cover.svg", W, H, "QuietFrame: stay silent, or say you're unsure",
        "Magazine-style cover. Masthead QuietFrame. Headline: Stay silent, or say you're unsure. Glasses for blind and low-vision people that speak only when they are sure enough, and say so when they are not, plus a memory app with the same rule. Figures: under US$35 to build (US$32.29 itemised), a 0.70 confidence gate, and 9 of 64 users still wearing it. Beside it, a render of the v0.4 enclosure with an orange scan line moving over it.",
        style, body)


# ------------------------------------------------------------------ fig 1 pipeline
def pipeline():
    W, H = 1200, 560
    scenes = [("Crosswalk", *quoted("crosswalk"), "orientation prompt", INK),
              ("Unknown object", *quoted("low-confidence"), "never a direction", GREY),
              ("Red light", *quoted("red-light"), "urgent · never a command", ORANGE)]
    y0 = 236
    frame = (f'<rect x="56" y="{y0}" width="220" height="200" fill="none" stroke="{INK}" stroke-width="1.5"/>' +
             T(76, y0 + 34, "01  Camera", 15, "M", GREY) +
             f'<rect x="96" y="{y0+70}" width="140" height="92" fill="{INK}"/>'
             f'<circle cx="166" cy="{y0+116}" r="28" fill="{PAPER}"/><circle cx="166" cy="{y0+116}" r="14" fill="{INK}"/>' +
             T(76, y0 + 186, "one frame, never stored", 14, "B", GREY))
    obs_x, gate_cx, out_x = 316, 640, 760
    groups = []
    for i, (kind, c, word, note, col) in enumerate(scenes, 1):
        ok = c >= 0.70
        bar = 248
        groups.append(
            f'<g class="s s{i}" opacity="{1 if i == 1 else 0}">' +
            T(obs_x + 20, y0 + 84, kind, 28, "D") +
            T(obs_x + 20, y0 + 114, f"confidence {c:.2f}", 15, "M", GREY) +
            f'<rect x="{obs_x+20}" y="{y0+138}" width="{bar}" height="6" fill="{SOFT}"/>'
            f'<rect x="{obs_x+20}" y="{y0+138}" width="{bar*c:.0f}" height="6" fill="{INK if ok else GREY}"/>'
            f'<rect x="{obs_x+20+bar*0.7-1:.0f}" y="{y0+128}" width="3" height="26" fill="{ORANGE}"/>' +
            T(gate_cx, y0 + 170, "pass" if ok else "below the gate", 15, "M", INK if ok else GREY, "middle") +
            T(out_x + 28, y0 + 112, word, 54, "D", col) +
            T(out_x + 28, y0 + 150, note, 16, "M", GREY) + "</g>")
    body = (
        header(1, "How a frame becomes a word",
               "Camera → observation → the 0.70 gate → a prompt of one to three words.") +
        frame +
        f'<rect x="{obs_x}" y="{y0}" width="288" height="200" fill="none" stroke="{INK}" stroke-width="1.5"/>' +
        T(obs_x + 20, y0 + 34, "02  Observation", 15, "M", GREY) +
        f'<line x1="276" y1="{y0+100}" x2="{obs_x}" y2="{y0+100}" stroke="{INK}" stroke-width="1.5"/>'
        f'<line x1="{obs_x+288}" y1="{y0+100}" x2="{gate_cx-36}" y2="{y0+100}" stroke="{INK}" stroke-width="1.5"/>'
        f'<line x1="{gate_cx+36}" y1="{y0+100}" x2="{out_x}" y2="{y0+100}" stroke="{INK}" stroke-width="1.5"/>' +
        f'<rect x="{gate_cx-36}" y="{y0+64}" width="72" height="72" fill="{PAPER}" stroke="{ORANGE}" stroke-width="3" transform="rotate(45 {gate_cx} {y0+100})"/>' +
        T(gate_cx, y0 + 106, "0.70", 17, "M", INK, "middle") +
        T(gate_cx, y0 - 14, "03  Gate", 15, "M", GREY, "middle") +
        f'<rect x="{out_x}" y="{y0}" width="{W-56-out_x}" height="200" fill="none" stroke="{INK}" stroke-width="1.5"/>' +
        T(out_x + 28, y0 + 34, "04  Spoken", 15, "M", GREY) +
        f'<circle class="pulse" cx="276" cy="{y0+100}" r="7" fill="{ORANGE}"/>' +
        "".join(groups) +
        footer(H - 40, "Shown in English. The glasses speak Mandarin by default; set QUIETFRAME_LOCALE=en for English.",
               "Demo scenes: 0.85 · 0.40 · 0.96")
    )
    style = (".s{animation:12s linear infinite}.s1{animation-name:a1}.s2{animation-name:a2}.s3{animation-name:a3}"
             "@keyframes a1{0%,30%{opacity:1}33.3%,97%{opacity:0}100%{opacity:1}}"
             "@keyframes a2{0%,33.3%{opacity:0}36.6%,63.3%{opacity:1}66.6%,100%{opacity:0}}"
             "@keyframes a3{0%,66.6%{opacity:0}69.9%,96.6%{opacity:1}100%{opacity:0}}"
             ".pulse{animation:go 4s cubic-bezier(.5,0,.3,1) infinite}"
             "@keyframes go{0%{transform:translateX(0);opacity:0}10%{opacity:1}75%{transform:translateX(484px);opacity:1}85%,100%{transform:translateX(484px);opacity:0}}")
    svg("pipeline.svg", W, H, "How a frame becomes a word",
        "Animated diagram in four boxes: camera, observation, the 0.70 gate, spoken. It cycles through three demo scenes: a crosswalk at 0.85 passes and is spoken as Crosswalk; an unknown object at 0.40 is below the gate and is spoken only as Uncertain; a red light at 0.96 passes and is spoken as Red light, an urgent prompt that is never a command.",
        style, body)


# ------------------------------------------------------------------ fig 2 gate
def gate():
    W, H = 1200, 640
    rows = [("Red light", *quoted("red-light"), ORANGE), ("Crosswalk", *quoted("crosswalk"), INK),
            ("Pole, 1.1 m", *quoted("pole-close"), ORANGE), ("Green light", *quoted("green-below-gate"), GREY),
            ("Unknown object", *quoted("low-confidence"), GREY)]
    X0, BW, y = 300, 520, 218
    parts = []
    for i, (label, v, out, col) in enumerate(rows):
        yy = y + i * 62
        ok = v >= 0.70
        parts.append(
            T(56, yy + 16, label, 22, "D" if ok else "B", INK if ok else GREY) +
            f'<rect x="{X0}" y="{yy}" width="{BW}" height="20" fill="{SOFT}"/>' +
            f'<rect class="bar b{i}" x="{X0}" y="{yy}" width="{BW*v:.0f}" height="20" fill="{INK if ok else "#B9B7B0"}"/>' +
            T(X0 + BW + 18, yy + 16, f"{v:.2f}", 16, "M", GREY) +
            f'<g class="out o{i}">' + T(X0 + BW + 90, yy + 18, out, 26, "D", col) + "</g>")
    gx = X0 + BW * 0.70
    style = (".bar{transform-box:fill-box;transform-origin:left center;animation:grow 8s cubic-bezier(.2,.7,.2,1) infinite}"
             ".out{animation:show 8s linear infinite}"
             "@keyframes grow{0%{transform:scaleX(0);opacity:1}22%,92%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}"
             "@keyframes show{0%,26%{opacity:0}32%,92%{opacity:1}100%{opacity:0}}" +
             "".join(f".b{i},.o{i}{{animation-delay:{i*0.22:.2f}s}}" for i in range(5)))
    body = (header(2, "The gate decides what may be said",
                   "Above 0.70: a short prompt. Below it: only “uncertain”, never a direction.") +
            "".join(parts) +
            f'<line x1="{gx:.0f}" y1="196" x2="{gx:.0f}" y2="{y+4*62+44}" stroke="{ORANGE}" stroke-width="3"/>' +
            T(gx, 190, "0.70", 16, "M", ORANGE, "middle") +
            T(56, H - 92, f"A green light above the gate is still only reported (“{quoted('green-unconfirmed')[1]}”), never a permission to cross.", 17, "B", GREY) +
            footer(H - 40, "Prompts shown in English; spoken in Mandarin by default.", "quietframe/guidance.py"))
    svg("confidence-gate.svg", W, H, "The 0.70 confidence gate",
        "Animated bar chart of five observations against an orange line at 0.70. Red light 0.96, crosswalk 0.85 and a pole at 1.1 metres 0.78 clear the gate and become short prompts. A green light at 0.66 and an unknown object at 0.40 do not, and the only output is Uncertain.",
        style, body)


# ------------------------------------------------------------------ fig 3 speech preemption
def speech():
    W, H = 1200, 560
    L, R = 220, 1000
    def lane(y, name):
        return T(56, y + 36, name, 14, "M", GREY)
    bars = "".join(f'<rect x="{1040+i*20}" y="{250-h/2}" width="10" height="{h}" fill="{INK}"/>' for i, h in enumerate([28, 56, 40, 64, 32]))
    style = (".p1{transform-box:fill-box;transform-origin:left center;animation:p1 9s linear infinite}"
             "@keyframes p1{0%{transform:scaleX(0)}33%,100%{transform:scaleX(.5)}}"
             ".cut{animation:cut 9s linear infinite}@keyframes cut{0%,33%{opacity:0}36%,95%{opacity:1}100%{opacity:0}}"
             ".q{animation:q 9s linear infinite}@keyframes q{0%,8%{opacity:0}12%,33%{opacity:1}36%,100%{opacity:.28}}"
             ".st{transform-box:fill-box;transform-origin:left center;animation:st 9s linear infinite}@keyframes st{0%,33%{transform:scaleX(0)}38%,100%{transform:scaleX(1)}}"
             ".u{animation:u 9s cubic-bezier(.2,.8,.2,1) infinite}@keyframes u{0%,31%{opacity:0;transform:translateY(-18px)}35%,95%{opacity:1;transform:translateY(0)}100%{opacity:0}}"
             ".p2{transform-box:fill-box;transform-origin:left center;animation:p2 9s linear infinite}@keyframes p2{0%,35%{transform:scaleX(0)}62%,100%{transform:scaleX(1)}}"
             ".wave rect{transform-box:fill-box;transform-origin:center;animation:w .55s ease-in-out infinite alternate}"
             "@keyframes w{from{transform:scaleY(.35)}to{transform:scaleY(1)}}"
             ".wave rect:nth-child(2){animation-delay:.12s}.wave rect:nth-child(3){animation-delay:.24s}.wave rect:nth-child(4){animation-delay:.36s}.wave rect:nth-child(5){animation-delay:.48s}")
    body = (header(3, "The newest urgent thing always wins",
                   "One earpiece, one voice. An urgent prompt clears the queue and cuts off the current sentence.") +
            lane(196, "Speaking") + lane(276, "Waiting") + lane(356, "Urgent") +
            f'<rect x="{L}" y="206" width="{R-L}" height="40" fill="{SOFT}"/>'
            f'<rect class="p1" x="{L}" y="206" width="{R-L}" height="40" fill="{INK}"/>' +
            T(L + 18, 233, quoted("obstacle-ahead")[1], 20, "D", PAPER) +
            f'<g class="cut">{T(L + (R-L)/2 + 20, 233, "— interrupted", 18, "M", ORANGE)}</g>' +
            f'<g class="q"><rect x="{L}" y="286" width="300" height="40" fill="none" stroke="{INK}" stroke-width="1.5"/>' +
            T(L + 18, 313, quoted("crosswalk")[1], 20, "D") +
            f'<rect class="st" x="{L+12}" y="304" width="276" height="3" fill="{ORANGE}"/></g>' +
            f'<g class="cut">{T(L + 324, 313, "dropped: stale prompts are never read out", 16, "M", GREY)}</g>' +
            f'<g class="u"><rect x="{L}" y="366" width="{R-L}" height="40" fill="none" stroke="{ORANGE}" stroke-width="2"/>'
            f'<rect class="p2" x="{L}" y="366" width="{R-L}" height="40" fill="{ORANGE}"/>' +
            T(L + 18, 393, quoted("red-light")[1], 20, "D", INK) + T(R - 18, 393, "urgent prompt · never a command", 15, "M", INK, "end") + "</g>" +
            f'<g class="wave">{bars}</g>' + T(1040, 312, "speaker", 14, "M", GREY) +
            T(56, H - 92, "Ordinary prompts keep only the newest one waiting, so the user never hears old news.", 17, "B", GREY) +
            footer(H - 40, "SpeechSink.interrupt() · PriorityAnnouncer", "quietframe/speech.py"))
    svg("speech-preemption.svg", W, H, "Urgent prompts interrupt older speech",
        "Animated timeline with three lanes. The glasses are saying Obstacle ahead, with Crosswalk waiting. An urgent Red light prompt arrives in orange, interrupts the sentence being spoken, drops the waiting prompt, and plays at once.",
        style, body)


# ------------------------------------------------------------------ fig 4 lifelog
def lifelog():
    W, H = 1200, 560
    steps = [("Capture", "a frame every 5 minutes", "audio only after consent"),
             ("Keep", "on the owner’s hardware", "local-first is on"),
             ("Understand", "a four-part day summary", "weak evidence: uncertain"),
             ("Ask", "every answer cites a record", "or says “not in records”"),
             ("Forget", "auto-delete after 14 days", "one-tap pause, any time")]
    x0, step, y = 56, 221.6, 250
    parts = []
    for i, (t, a, b) in enumerate(steps):
        x = x0 + i * step
        parts.append(
            f'<g class="n n{i}"><rect x="{x}" y="{y}" width="{step-18}" height="200" fill="{PAPER}" stroke="{INK}" stroke-width="1.5"/></g>' +
            T(x + 18, y + 36, f"{i+1:02d}", 15, "M", GREY) +
            T(x + 18, y + 96, t, 30, "D") +
            T(x + 18, y + 140, a, 15) + T(x + 18, y + 162, b, 15, "B", GREY))
    style = (".n rect{animation:hl 10s steps(1) infinite}"
             f"@keyframes hl{{0%{{stroke:{ORANGE};stroke-width:4}}20%,100%{{stroke:{INK};stroke-width:1.5}}}}" +
             "".join(f".n{i} rect{{animation-delay:{i*2}s}}" for i in range(5)) +
             ".track{transform-box:fill-box;transform-origin:left center;animation:tr 10s linear infinite}@keyframes tr{from{transform:scaleX(0)}to{transform:scaleX(1)}}")
    body = (header(4, "Lifelog: a day you can ask back",
                   "The same honesty rule, applied to memory: an answer cites evidence, or says it has none.") +
            f'<rect x="56" y="214" width="{W-112}" height="4" fill="{SOFT}"/><rect class="track" x="56" y="214" width="{W-112}" height="4" fill="{ORANGE}"/>' +
            "".join(parts) +
            footer(H - 40, "The demo runs on a sample day; real capture is not wired in yet.", "lifelog/"))
    svg("lifelog-loop.svg", W, H, "The Lifelog loop",
        "Five steps in a row, highlighted in turn by an orange progress line: capture a frame every five minutes with audio only after consent; keep it on the owner's hardware with local-first on; understand it as a four-part day summary; ask, with every answer citing a record or saying not in records; forget, with automatic deletion after 14 days.",
        style, body)


# ------------------------------------------------------------------ fig 5 ask
def ask():
    W, H = 1200, 520
    cases = [("What did I eat for breakfast?", "Answered", INK, "Cites a record: E1 · 08:12, kitchen frame."),
             ("Where did I put the screwdriver?", "No answer", ORANGE, "Closest question: “Where did I put the screws?” Tap to open it."),
             ("Where is my charger?", "Not in records", GREY, "Nothing in the day supports an answer, so none is invented.")]
    groups = []
    for i, (q, tag, col, line) in enumerate(cases):
        groups.append(
            f'<g class="c c{i}" opacity="{1 if i == 0 else 0}">' +
            T(56, 250, "Q", 18, "M", GREY) + T(96, 252, q, 36, "D") +
            f'<line x1="56" y1="284" x2="{W-56}" y2="284" stroke="{RULE}"/>' +
            f'<rect x="96" y="312" width="{len(tag)*12+36}" height="34" fill="{col}"/>' +
            T(114, 335, tag, 17, "M", PAPER if col != GREY else PAPER) +
            T(96, 392, line, 22) + "</g>")
    dots = "".join(f'<rect class="d d{i}" x="{W-56-3*28+i*28}" y="236" width="16" height="16" fill="{RULE}"/>' for i in range(3))
    style = (".c{animation:12s linear infinite}.c0{animation-name:a0}.c1{animation-name:a1}.c2{animation-name:a2}"
             "@keyframes a0{0%,30%{opacity:1}33.3%,97%{opacity:0}100%{opacity:1}}"
             "@keyframes a1{0%,33.3%{opacity:0}36.6%,63.3%{opacity:1}66.6%,100%{opacity:0}}"
             "@keyframes a2{0%,66.6%{opacity:0}69.9%,96.6%{opacity:1}100%{opacity:0}}"
             f".d{{animation:12s steps(1) infinite}}.d0{{animation-name:k0}}.d1{{animation-name:k1}}.d2{{animation-name:k2}}"
             f"@keyframes k0{{0%{{fill:{INK}}}33.3%,100%{{fill:{RULE}}}}}"
             f"@keyframes k1{{0%{{fill:{RULE}}}33.3%{{fill:{INK}}}66.6%,100%{{fill:{RULE}}}}}"
             f"@keyframes k2{{0%{{fill:{RULE}}}66.6%{{fill:{INK}}}100%{{fill:{RULE}}}}}")
    body = (header(5, "Ask your day: three honest outcomes",
                   "It never shows the answer to a different question as if it were yours.") +
            dots + "".join(groups) +
            footer(H - 40, "Sample-day questions from the demo app.", "lifelog/app/src/lib/askMatch.ts"))
    svg("ask-honesty.svg", W, H, "Three honest Ask outcomes",
        "Animated cards cycling through three questions. What did I eat for breakfast is answered and cites a record. Where did I put the screwdriver gets no answer and the closest prepared question is offered. Where is my charger says not in records, because nothing supports an answer.",
        style, body)


# ------------------------------------------------------------------ fig 6 north star
def north_star():
    W, H = 1200, 520
    cells = []
    for i in range(64):
        r, c = divmod(i, 16)
        x, y = 56 + c * 36, 214 + r * 36
        if i < 9:
            cells.append(f'<rect class="k k{i}" x="{x}" y="{y}" width="28" height="28" fill="{ORANGE}"/>')
        else:
            cells.append(f'<rect x="{x}" y="{y}" width="28" height="28" fill="none" stroke="{RULE}" stroke-width="1.5"/>')
    style = (".k{transform-box:fill-box;transform-origin:center;animation:pop 7s cubic-bezier(.2,.8,.2,1) infinite}"
             "@keyframes pop{0%{transform:scale(0)}10%,92%{transform:scale(1)}100%{transform:scale(0)}}" +
             "".join(f".k{i}{{animation-delay:{i*.16:.2f}s}}" for i in range(9)))
    body = (header(6, "The number we steer by",
                   "One square per survey respondent who used the glasses. Orange: still wearing them.") +
            "".join(cells) +
            T(700, 300, "9 of 64", 104, "D") +
            T(704, 344, "still use the glasses · 14%", 22, "B") +
            T(704, 380, "Self-reported, 2026 survey, 85 responses.", 16, "M", GREY) +
            T(704, 404, "Re-asked with the same wording after v2.", 16, "M", GREY) +
            footer(H - 40, "Retention is the north star: docs/ROADMAP.md", "data/feedback/summary.json"))
    svg("north-star.svg", W, H, "North star: 9 of 64 still use the glasses",
        "A grid of 64 squares, one per survey respondent who used the glasses; 9 fill in orange because those people still use them, 14 percent. Self-reported in the 2026 survey of 85 responses. Retention is the project's north star.",
        style, body)


if __name__ == "__main__":
    for fn in (cover, pipeline, gate, speech, lifelog, ask, north_star):
        fn()
