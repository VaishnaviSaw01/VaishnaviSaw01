"""Generate the SVG header and project cards used in the profile README.

Run from the repo root:  python3 scripts/build_assets.py
Every asset is written in a dark and a light variant under assets/.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

THEMES = {
    "dark": dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3",
                 muted="#8b949e", faint="#21262d", prompt="#7ee787", path="#79c0ff",
                 chip_text="#e6edf3"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328",
                  muted="#59636e", faint="#eaeef2", prompt="#1a7f37", path="#0969da",
                  chip_text="#1f2328"),
}

# ---------------------------------------------------------------- header ---

TERMINAL = [
    ("cmd", "whoami"),
    ("out", "vaishnavi saw · software developer · jamshedpur, india"),
    ("cmd", "cat focus.txt"),
    ("out", "LLM-powered products · distributed systems · cloud-native infra"),
    ("cmd", "ls ~/shipped"),
    ("ls", "articulate  insightbull  livecollab  swarmsim  logbook  userve"),
]


def header(t):
    """Terminal that types itself out.

    Every animation starts at 0s and runs over the same total timeline, so the
    un-animated base state is the finished terminal: viewers that don't play
    SVG animation still see all the text instead of an empty box.
    """
    w, h = 1000, 330
    x0, y0, lh = 40, 118, 30
    char_w = 9.0  # approx width of a 15px monospace glyph

    # First pass: when does each line start, and how long does it take?
    timeline, start = [], 0.6
    for kind, line in TERMINAL:
        n = len(line) + 4 if kind == "cmd" else len(line)
        dur = max(0.5, len(line) * 0.06) if kind == "cmd" else 0.0
        timeline.append((start, dur, n))
        start += dur + (0.35 if kind == "cmd" else 0.25)
    total = start + 0.05

    def kt(sec):
        return f"{min(sec / total, 1):.4f}"

    parts, clips = [], []
    for i, ((kind, line), (st, dur, n)) in enumerate(zip(TERMINAL, timeline)):
        y = y0 + i * lh
        if kind == "cmd":
            prefix = f'<tspan fill="{t["prompt"]}">~</tspan><tspan fill="{t["path"]}"> $ </tspan>'
            shown = escape(line)
        else:
            color = t["text"] if kind == "out" else t["path"]
            prefix = ""
            shown = f'<tspan fill="{color}">{escape(line)}</tspan>'
        full = n * char_w + 20
        times, vals = ["0"], ["0"]
        if kind == "cmd":
            for k in range(n):
                times.append(kt(st + dur * k / n))
                vals.append(f"{(k + 1) * char_w:.1f}" if k < n - 1 else f"{full:.0f}")
        else:
            times.append(kt(st))
            vals.append(f"{full:.0f}")
        clips.append(
            f'<clipPath id="c{i}"><rect x="{x0}" y="{y - 22}" height="30" width="{full:.0f}">'
            f'<animate attributeName="width" begin="0s" dur="{total:.2f}s" fill="freeze" '
            f'calcMode="discrete" keyTimes="{";".join(times)}" values="{";".join(vals)}"/>'
            f'</rect></clipPath>'
        )
        parts.append(
            f'<text x="{x0}" y="{y}" clip-path="url(#c{i})" font-family="{MONO}" '
            f'font-size="15" fill="{t["text"]}">{prefix}{shown}</text>'
        )
    cursor_y = y0 + len(TERMINAL) * lh
    cursor = (
        f'<g><animate attributeName="opacity" begin="0s" dur="{total:.2f}s" fill="freeze" '
        f'calcMode="discrete" keyTimes="0;{kt(total - 0.05)}" values="0;1"/>'
        f'<text x="{x0}" y="{cursor_y}" font-family="{MONO}" font-size="15">'
        f'<tspan fill="{t["prompt"]}">~</tspan><tspan fill="{t["path"]}"> $ </tspan></text>'
        f'<rect x="{x0 + 4 * char_w}" y="{cursor_y - 15}" width="9" height="19" fill="{t["text"]}">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" '
        f'begin="0s" repeatCount="indefinite"/></rect></g>'
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Vaishnavi Saw: software developer">
<defs>
  <linearGradient id="name" x1="0" x2="1">
    <stop offset="0" stop-color="#a371f7"/><stop offset="0.5" stop-color="#58a6ff"/><stop offset="1" stop-color="#3fb950"/>
  </linearGradient>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{t["faint"]}" stroke-width="1"/>
  </pattern>
  {"".join(clips)}
</defs>
<rect width="{w}" height="{h}" rx="14" fill="{t["bg"]}"/>
<rect width="{w}" height="{h}" rx="14" fill="url(#grid)" opacity="0.6"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t["border"]}"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="44" rx="14" fill="{t["panel"]}"/>
<rect x="0.5" y="30" width="{w - 1}" height="15" fill="{t["panel"]}"/>
<line x1="0" y1="45" x2="{w}" y2="45" stroke="{t["border"]}"/>
<circle cx="26" cy="23" r="6" fill="#ff5f57"/><circle cx="46" cy="23" r="6" fill="#febc2e"/><circle cx="66" cy="23" r="6" fill="#28c840"/>
<text x="{w / 2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{t["muted"]}">vaishnavi@github: ~</text>
<text x="{w - 40}" y="96" text-anchor="end" font-family="{SANS}" font-size="40" font-weight="700" fill="url(#name)">Vaishnavi Saw</text>
<text x="{w - 40}" y="124" text-anchor="end" font-family="{SANS}" font-size="15" fill="{t["muted"]}">Full-stack · GenAI · Cloud</text>
{"".join(parts)}
{cursor}
</svg>
'''


# ----------------------------------------------------------------- cards ---

PROJECTS = [
    dict(slug="articulate", title="Articulate", accent="#d97757", kind="GenAI · EdTech",
         tagline="Interview practice that grades your code and your spoken explanation separately.",
         detail="Two independent Claude tool-use calls · local Whisper speech-to-text · filler-word and pause metrics computed in plain code",
         stack=["TypeScript", "React", "Claude API", "Whisper", "PostgreSQL", "Docker"]),
    dict(slug="insightbull", title="InsightBull", accent="#3fb950", kind="ML · FinTech",
         tagline="Stock-market sentiment platform that lines news sentiment up against price movement.",
         detail="Hybrid FinBERT + Gemma 3 27B scoring · scheduled multi-source news pipeline · admin dashboard",
         stack=["FastAPI", "React", "TypeScript", "FinBERT", "pytest", "CI"]),
    dict(slug="livecollab", title="LiveCollab", accent="#58a6ff", kind="Distributed systems",
         tagline="Real-time collaborative code editor with conflict-free simultaneous editing.",
         detail="Yjs CRDTs, no locking · Redis pub/sub presence across instances · Postgres snapshots · k6 load tests",
         stack=["TypeScript", "Yjs", "WebSockets", "Redis", "PostgreSQL", "k6"]),
    dict(slug="swarmsim", title="SwarmSim", accent="#e3b341", kind="Simulation · Multi-agent",
         tagline="Multi-agent opinion-dynamics engine running on a small-world social graph.",
         detail="TF-IDF + sentiment seeding · convergence and cluster metrics · fully offline, no API keys",
         stack=["Python", "NetworkX", "scikit-learn", "FastAPI", "pytest", "Docker"]),
    dict(slug="logbook", title="LogBook", accent="#a371f7", kind="DevSecOps · Cloud",
         tagline="Business-ledger platform re-architected from a MERN monolith into microservices on AWS EKS.",
         detail="Jenkins CI · Trivy image scans · Helm charts · Prometheus and Grafana monitoring",
         stack=["Node.js", "Kubernetes", "AWS EKS", "Helm", "Jenkins", "Grafana"]),
    dict(slug="userve", title="UServe", accent="#f778ba", kind="Full-stack · Marketplace",
         tagline="Open local-services marketplace: discover, book, chat with and review providers.",
         detail="Customer, provider and admin roles · admin ID verification · Socket.io chat · Jest API tests",
         stack=["React", "Express", "MongoDB", "Socket.io", "JWT", "Jest"]),
]


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def card(p, t):
    w, h = 480, 250
    tag_lines = wrap(p["tagline"], 50)
    det_lines = wrap(p["detail"], 62)
    y = 92
    body = []
    for line in tag_lines:
        body.append(f'<text x="24" y="{y}" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["text"]}">{escape(line)}</text>')
        y += 21
    y += 6
    for line in det_lines:
        body.append(f'<text x="24" y="{y}" font-family="{SANS}" font-size="13" fill="{t["muted"]}">{escape(line)}</text>')
        y += 18
    chips, cx = [], 24
    for s in p["stack"]:
        cw = len(s) * 6.6 + 18
        if cx + cw > w - 24:
            break
        chips.append(
            f'<rect x="{cx}" y="{h - 44}" width="{cw:.0f}" height="22" rx="11" fill="{p["accent"]}" fill-opacity="0.14" stroke="{p["accent"]}" stroke-opacity="0.45"/>'
            f'<text x="{cx + cw / 2:.0f}" y="{h - 29}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{t["chip_text"]}">{escape(s)}</text>'
        )
        cx += cw + 6
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(p["title"])}: {escape(p["tagline"])}">
<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
  <stop offset="0" stop-color="{p["accent"]}" stop-opacity="0.16"/><stop offset="0.55" stop-color="{p["accent"]}" stop-opacity="0"/>
</linearGradient></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="url(#g)"/>
<rect x="0" y="18" width="4" height="40" rx="2" fill="{p["accent"]}"/>
<text x="24" y="46" font-family="{SANS}" font-size="22" font-weight="700" fill="{t["text"]}">{escape(p["title"])}</text>
<text x="{w - 24}" y="44" text-anchor="end" font-family="{MONO}" font-size="11" fill="{p["accent"]}">{escape(p["kind"].upper())}</text>
{"".join(body)}
{"".join(chips)}
</svg>
'''


def main():
    OUT.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"header-{name}.svg").write_text(header(t))
        for p in PROJECTS:
            (OUT / f"card-{p['slug']}-{name}.svg").write_text(card(p, t))
    print(f"wrote {len(list(OUT.glob('*.svg')))} SVGs to {OUT}")


if __name__ == "__main__":
    main()
