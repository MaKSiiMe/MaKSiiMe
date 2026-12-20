"""Le profil complet en DA « session d'agent » : une carte par commande /…

python3 scripts/agent.py --user MaKSiiMe --out assets
Faits issus du CV (décembre 2026) et des données publiques GitHub.
"""
import argparse
import datetime as dt
import os
import re

import diagram
from gh import activity_data, ago, esc, fr, icon, level, profile

W = 900


_uid = [0]

# ── Animations en boucle ─────────────────────────────────────────────────────
# Chaque carte rejoue sa séquence toutes les CYCLE secondes : apparition (2 à 3 s), état final
# affiché, fondu vers le noir à la fin du cycle, puis on recommence. animation-delay ne valant que
# pour le premier tour, chaque délai devient un palier en pourcentage d'une animation infinie.
CYCLE = 14.0
OUT = 95.5            # % du cycle où commence le fondu de fin
_CSS = []


def pct(t):
    return min(100 * t / CYCLE, OUT - .1)


def loop(frames, timing="ease", extra=""):
    """Enregistre une animation infinie et renvoie le nom de sa classe."""
    _uid[0] += 1
    name = f"L{_uid[0]}"
    _CSS.append(f"@keyframes {name}{{{frames}}}.{name}{{{extra}animation:{name} {CYCLE:g}s {timing} infinite}}")
    return name


def close():
    """Fin d'un SVG : les règles d'animation enregistrées pendant sa construction, puis </svg>."""
    css = "".join(_CSS)
    _CSS.clear()
    return (f"<style>{css}</style>" if css else "") + "</svg>"


def svg_open(w, h, font, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{font}" font-size="14">'
            "<style>text{white-space:pre}"
            ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
            ".pulse{animation:pu 1.6s ease-in-out infinite}@keyframes pu{50%{opacity:.25}}"
            ".spin{display:inline-block;animation:sp 1s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes sp{to{transform:rotate(360deg)}}"
            + extra + "</style>")


def fade(d, dur=.3):
    """Apparaît à d secondes, reste visible, s'efface en fin de cycle."""
    return f'class="{loop(f"0%,{pct(d):.2f}%{{opacity:0}}{pct(d + dur):.2f}%,{OUT}%{{opacity:1}}100%{{opacity:0}}")}"'


def window(t0, t1):
    """Visible seulement entre t0 et t1 (secondes) à chaque cycle."""
    a, b = pct(t0), pct(t1)
    return f'class="{loop(f"0%,{a:.2f}%{{opacity:0}}{a + .01:.2f}%,{b:.2f}%{{opacity:1}}{b + .01:.2f}%,100%{{opacity:0}}", "linear")}"'


def pop(d, dur=.35):
    """Case qui surgit (léger rebond)."""
    return f'class="{loop(f"0%,{pct(d):.2f}%{{transform:scale(0)}}{pct(d + dur):.2f}%,{OUT}%{{transform:scale(1)}}100%{{transform:scale(0)}}", "cubic-bezier(.3,1.4,.5,1)", "transform-box:fill-box;transform-origin:center;")}"'


def grow(d, dur=.8):
    """Barre qui se remplit de gauche à droite."""
    return f'class="{loop(f"0%,{pct(d):.2f}%{{transform:scaleX(0)}}{pct(d + dur):.2f}%,{OUT}%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}", "ease", "transform-box:fill-box;transform-origin:left;")}"'


def draw(d, length, dur=.25):
    """Trait qui se dessine."""
    return f'class="{loop(f"0%,{pct(d):.2f}%{{stroke-dashoffset:{length}}}{pct(d + dur):.2f}%,{OUT}%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:{length}}}", "ease", f"stroke-dasharray:{length};")}"'


MONO = "'JetBrains Mono','Cascadia Code',Consolas,Menlo,'DejaVu Sans Mono',monospace"
SANS = "Inter,'Segoe UI',-apple-system,system-ui,sans-serif"

AG = {"bg": "#0f1115", "panel": "#171a21", "border": "#2a2f3a", "fg": "#d4d7dd", "muted": "#7d8590",
      "title": "#ffffff", "accent": "#5eead4", "accent2": "#a78bfa", "ok": "#4ade80", "warn": "#fbbf24"}


def agent_user(y, text, d, cps=40):
    """La commande de l'utilisateur, tapée lettre par lettre : un cache de la couleur du fond
    glisse vers la droite par pas d'un caractère (CSS pur, steps())."""
    p = AG
    n = len(text)
    cw = 8.4
    t = d + .15
    x0 = 34 + 2 * cw                      # après « › »
    cover = loop(f"0%,{pct(t):.2f}%{{transform:translateX(0);animation-timing-function:steps({n},end)}}"
                 f"{pct(t + max(n / cps, .05)):.2f}%,100%{{transform:translateX({n * cw:.1f}px)}}", "linear")
    return (f'<g {fade(d)}><rect x="20" y="{y - 17}" width="{W - 40}" height="26" rx="6" fill="{p["panel"]}"/>'
            f'<rect x="20" y="{y - 17}" width="3" height="26" fill="{p["accent2"]}"/>'
            f'<text x="34" y="{y}"><tspan fill="{p["accent2"]}" font-weight="bold">› </tspan><tspan fill="{p["title"]}">{esc(text)}</tspan></text>'
            f'<rect class="{cover}" x="{x0:.1f}" y="{y - 15}" width="{n * cw + 24:.1f}" height="22" fill="{p["panel"]}"/></g>')


def agent_tool(y, call, arg, result, d, wait=.4):
    """Appel d'outil : la ligne, un indicateur qui tourne, puis le résultat."""
    p = AG
    return (f'<g {fade(d)}><text x="24" y="{y}"><tspan fill="{p["ok"]}">● </tspan><tspan fill="{p["title"]}" font-weight="bold">{esc(call)}</tspan>'
            f'<tspan fill="{p["muted"]}">({esc(arg)})</tspan></text></g>'
            f'<g {window(d + .05, d + wait)}><text x="44" y="{y + 19}" font-size="13" fill="{p["warn"]}"><tspan class="spin">✻</tspan> running…</text></g>'
            f'<text {fade(d + wait)} x="44" y="{y + 19}" fill="{p["muted"]}" font-size="13">⎿  {esc(result)}</text>')


def count_up(x, y, value, fmt, color, d, size=24):
    """Un nombre qui défile jusqu'à sa valeur en 5 étapes, à chaque cycle."""
    steps = [.12, .35, .6, .85, 1]
    slot = .09
    out = []
    for k, f in enumerate(steps):
        t0 = d + k * slot
        if k < len(steps) - 1:
            cls = window(t0, t0 + slot - .005)
        else:
            cls = f'class="{loop(f"0%,{pct(t0):.2f}%{{opacity:0}}{pct(t0) + .01:.2f}%,{OUT}%{{opacity:1}}100%{{opacity:0}}", "linear")}"'
        out.append(f'<text {cls} x="{x}" y="{y}" font-size="{size}" font-weight="bold" fill="{color}">{esc(fmt(round(value * f)))}</text>')
    return "".join(out)


P = dict(AG, err="#f87171", sky="#38bdf8", pink="#f472b6", slate="#94a3b8",
         levels=["#1c2128", "#134e4a", "#0f766e", "#14b8a6", "#5eead4"])
SECTIONS = ["stats", "stack", "projects", "architecture", "career", "now", "contact"]

ME = {
    "name": "Maxime Truel",
    "title": "AI & full-stack developer",
    "school": "Bachelor Machine Learning & AI — Holberton School (Oct 2024 – May 2026), RNCP level 6 CDA",
    "intern": "MLOps & Computer Vision engineer intern — Manako (Jun – Aug 2026, remote)",
    "where": "Millau / Toulouse · on-site, hybrid or remote",
    "looking": "CDD / CDI in AI / ML or software development",
}

PROJECTS = [
    {"slug": "pokemonblue", "short": "RL agent playing a Game Boy RPG from pixels", "repo": "PokemonBlueExperiments", "name": "Pokémon Blue RL agent", "status": "paused",
     "what": "autonomous RL agent that plays a Game Boy RPG from pixels + RAM",
     "facts": ["MaskablePPO · CNN + GRU · 12 parallel environments", "6-term reward shaping · validated my AI specialization",
               "next: an agent that beats the Pokémon League"],
     "stack": ["python", "pytorch"]},
    {"slug": "voxelplace", "short": "real-time canvas, web ↔ Minecraft", "repo": "VoxelPlace", "name": "VoxelPlace", "status": "live",
     "what": "real-time r/place canvas, playable from the web and from Minecraft",
     "facts": ["2048×2048 shared canvas · Socket.io + Redis pub/sub", "JWT auth · GDPR · CI/CD with GitHub Actions",
               "validated my RNCP 6 CDA title"],
     "stack": ["nextjs", "nodejs", "redis", "postgres", "java"]},
    {"slug": "pitwall", "short": "Trackmania server controller in Rust", "repo": "PitWall", "name": "PitWall", "status": "live",
     "what": "open-source Trackmania 2020 server controller",
     "facts": ["Rust · 8 crates · axum · sqlx / SQLite", "cup engine with Lua rules", "in production on my server · GitOps via Portainer"],
     "stack": ["rust", "sqlite", "lua", "docker"]},
    {"slug": "homelab", "short": "GitOps home server, fully monitored", "repo": "homelab", "name": "homelab", "status": "live",
     "what": "GitOps home server: every change is a reviewed PR",
     "facts": ["one stack per folder · CI-validated configs", "Prometheus · Loki · Grafana · alerts to Discord", "Tailscale access · restic backups"],
     "stack": ["docker", "githubactions", "prometheus", "grafana", "linux"]},
    {"slug": "satisfactory", "short": "factory planner from my game save", "repo": None, "name": "satisfactory-calc", "status": "private",
     "what": "factory planner built on my own Satisfactory save",
     "facts": ["parses the save file", "resource map · build plans", "runs on the homelab"],
     "stack": ["ts"]},
]

STACK = [
    ("ml", [("python", "Python"), ("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("opencv", "OpenCV"), ("sklearn", "scikit-learn")]),
    ("backend", [("nodejs", "Fastify"), ("redis", "Redis"), ("postgres", "PostgreSQL"), ("sqlite", "SQLite"), ("rust", "Rust · axum")]),
    ("web", [("ts", "TypeScript"), ("nextjs", "Next.js"), ("react", "React"), ("java", "Java")]),
    ("infra", [("docker", "Docker"), ("githubactions", "GitHub Actions"), ("linux", "Linux"), ("grafana", "Grafana"), ("prometheus", "Prometheus")]),
]

CAREER = [   # (quand, quoi, détail, statut)
    ("2016–2024", "Worked in 10+ sectors", "logistics · industry · retail · tech support", "done"),
    ("2018–2020", "BTS Systèmes Numériques", "Institut Limayrac, Toulouse · networks · testing", "done"),
    ("2024–2026", "Bachelor Machine Learning & AI", "Holberton School · 100+ projects · RNCP 6 CDA", "done"),
    ("2026", "MLOps & Computer Vision intern", "Manako (London, remote) · Jun – Aug", "done"),
    ("now", "Looking for my next role", "CDD / CDI · AI / ML or software", "wait"),
]

STATUS_COL = {"live": P["ok"], "paused": P["warn"], "private": P["muted"]}


def card(h, body, header=False, foot=None):
    """Morceau de la session : même fond et même bordure partout, en-tête seulement au début."""
    o = [svg_open(W, h, MONO, ".spin{animation:sp 1s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes sp{to{transform:rotate(360deg)}}"),
         f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="12" fill="{P["bg"]}" stroke="{P["border"]}"/>']
    if header:
        o += [f'<text x="22" y="30"><tspan fill="{P["accent"]}" font-weight="bold">◆ maksiime-agent</tspan>'
              f'<tspan fill="{P["muted"]}">  ~/profile · session started</tspan></text>',
              f'<text x="{W - 22}" y="30" text-anchor="end" fill="{P["muted"]}" font-size="12">tools: read · glob · bash · diagram</text>',
              f'<line x1="16" y1="44" x2="{W - 16}" y2="44" stroke="{P["border"]}"/>']
    o.append(body)
    if foot:
        o.append(f'<text x="{W - 22}" y="{h - 12}" text-anchor="end" fill="{P["muted"]}" font-size="11.5">{esc(foot)}</text>')
    o.append(close())
    return "\n".join(o)


def line(x, y, parts, d, size=14):
    """Une ligne de texte en plusieurs couleurs. parts : [(texte, couleur[, gras])]."""
    bold = ' font-weight="bold"'
    spans = "".join(f'<tspan fill="{s[1]}"{bold if len(s) > 2 and s[2] else ""}>{esc(s[0])}</tspan>' for s in parts)
    return f'<text {fade(d)} x="{x}" y="{y}" font-size="{size}">{spans}</text>'


# ── session ──────────────────────────────────────────────────────────────────
def session(prof):
    b, y = [], 76
    b.append(agent_user(y, "who is maksiime?", .2))
    y += 36
    b.append(f'<g {window(.75, 1.25)}><text x="24" y="{y}" fill="{P["warn"]}"><tspan class="spin">✻</tspan> Thinking…</text></g>')
    b.append(agent_tool(y, "Read", "CV_Maxime_Truel.pdf", "1 page · education, experience, projects", 1.25))
    b.append(agent_tool(y + 46, "Bash", "gh api users/MaKSiiMe", f"{fr(prof['contributions'])} contributions this year · {prof['public_repos']} public repos", 1.6))
    y += 100
    rows = [[(ME["name"], P["title"], True), (" — ", P["muted"]), (ME["title"], P["accent"], True)],
            [("▸ ", P["muted"]), (ME["school"], P["fg"])],
            [("▸ ", P["muted"]), (ME["intern"], P["fg"])],
            [("▸ ", P["muted"]), ("builds RL / computer-vision agents, real-time apps, and runs a GitOps homelab", P["fg"])],
            [("● ", P["ok"], True), ("open to work", P["ok"], True), (" — " + ME["looking"], P["fg"])]]
    for i, r in enumerate(rows):
        b.append(line(24, y + i * 23, r, 2.15 + i * .15))
    y += len(rows) * 23 + 14
    b.append(f'<text {fade(3.0)} x="24" y="{y}" fill="{P["muted"]}" font-size="12.5">↓ pick a command below, or scroll: the session continues<tspan class="blink" fill="{P["accent"]}"> ▌</tspan></text>')
    return card(y + 20, "\n".join(b), header=True)


def pill(cmd, glyph=None, ic=None):
    w = 34 + 9 * len(cmd) + (26 if ic else 0)
    o = [svg_open(w, 34, MONO), f'<rect x=".5" y=".5" width="{w - 1}" height="33" rx="17" fill="{P["panel"]}" stroke="{P["border"]}"/>']
    x = 17
    if ic:
        o.append(f'<image x="12" y="7" width="20" height="20" href="{icon(ic)}"/>')
        x = 40
    o.append(f'<text x="{x}" y="22" fill="{P["accent"]}">{esc(cmd)}</text>' + close())
    return "".join(o)


# ── /stats (remplace dashboard + cartes de stats) ────────────────────────────
def stats(prof):
    b, y = [], 34
    b.append(agent_user(y, "/stats", .1))
    y += 38
    b.append(agent_tool(y, "Bash", "gh api graphql --query contributions,languages", "ok · 1 call", .4))
    y += 56
    days_fmt = lambda n: f"{n} d"
    tiles = [("contributions", prof["contributions"], fr, P["accent"]), ("current streak", prof["streak"], days_fmt, P["warn"]),
             ("best streak", prof["longest"], days_fmt, P["pink"]), ("pull requests", prof["prs"], fr, P["sky"]),
             ("public repos", prof["public_repos"], str, P["accent2"])]
    tw = (W - 48 - 4 * 10) / 5
    for i, (k, v, fmt, c) in enumerate(tiles):
        x = 24 + i * (tw + 10)
        b.append(f'<g {fade(.9 + i * .08)}><rect x="{x}" y="{y}" width="{tw}" height="64" rx="8" fill="{P["panel"]}" stroke="{P["border"]}"/>'
                 f'<text x="{x + 12}" y="{y + 22}" font-size="11.5" fill="{P["muted"]}">{esc(k)}</text></g>')
        b.append(count_up(x + 12, y + 50, v, fmt, c, 1.0 + i * .08))
    y += 88
    days = prof["days"][-26 * 7:]
    peak = max((c for _, c in days), default=1) or 1
    first = dt.date.fromisoformat(days[0][0]).weekday()
    off = (first + 1) % 7
    b.append(f'<text {fade(1.1)} x="24" y="{y}" fill="{P["muted"]}" font-size="12.5">last 26 weeks · {fr(sum(c for _, c in days))} contributions</text>')
    for i, (_, c) in enumerate(days):
        k = i + off
        col, row = k // 7, k % 7
        b.append(f'<rect {pop(1.4 + col * .035 + row * .01)} x="{24 + col * 15}" y="{y + 12 + row * 15}" width="12" height="12" rx="2" fill="{P["levels"][level(c, peak)]}"/>')
    lx = 24 + 27 * 15 + 30
    b.append(f'<text {fade(1.3)} x="{lx}" y="{y}" fill="{P["muted"]}" font-size="12.5">languages · public repos</text>')
    cols = [P["accent"], P["warn"], P["pink"], P["sky"], P["accent2"]]
    for i, (n, share, _) in enumerate(prof["langs"][:5]):
        yy = y + 26 + i * 21
        bw = 210 * share / max(prof["langs"][0][1], .01)
        b.append(f'<text {fade(1.4 + i * .06)} x="{lx}" y="{yy}" font-size="13" fill="{P["fg"]}">{esc(n[:11])}</text>'
                 f'<rect x="{lx + 104}" y="{yy - 10}" width="210" height="11" rx="2" fill="{P["panel"]}"/>'
                 f'<rect {grow(1.5 + i * .06)} x="{lx + 104}" y="{yy - 10}" width="{bw:.1f}" height="11" rx="2" fill="{cols[i]}"/>'
                 f'<text {fade(1.8)} x="{lx + 330}" y="{yy}" font-size="12.5" fill="{P["muted"]}">{share * 100:.0f}%</text>')
    y += 12 + 7 * 15 + 18
    return card(y, "\n".join(b))


# ── /stack ───────────────────────────────────────────────────────────────────
def stack(prof):
    b, y = [], 34
    b.append(agent_user(y, "/stack", .1))
    y += 38
    b.append(agent_tool(y, "Read", "stack.yml", f"{sum(len(i) for _, i in STACK)} tools · 4 groups", .4))
    y += 56
    n = 0
    for g, items in STACK:
        b.append(f'<text {fade(.6)} x="24" y="{y + 22}" fill="{P["accent2"]}" font-weight="bold">{esc(g)}</text>')
        for i, (ic, name) in enumerate(items):
            x = 130 + i * 150
            b.append(f'<g {fade(.6 + n * .04)}><rect x="{x}" y="{y}" width="142" height="34" rx="17" fill="{P["panel"]}" stroke="{P["border"]}"/>'
                     f'<image x="{x + 8}" y="{y + 5}" width="24" height="24" href="{icon(ic)}"/>'
                     f'<text x="{x + 40}" y="{y + 22}" font-size="12.5" fill="{P["fg"]}">{esc(name)}</text></g>')
            n += 1
        y += 44
    return card(y + 6, "\n".join(b))


# ── /projects ────────────────────────────────────────────────────────────────
def projects_list(prof):
    by = {r["name"]: r for r in prof["repos"]}
    b, y = [], 34
    b.append(agent_user(y, "/projects", .1))
    y += 38
    b.append(agent_tool(y, "Glob", "projects/*/README.md", f"{len(PROJECTS)} projects · 3 live · 1 paused · 1 private", .4))
    y += 56
    for i, pr in enumerate(PROJECTS):
        r = by.get(pr["repo"]) if pr["repo"] else None
        when = ago(r["pushedAt"]) if r else "private repo"
        b.append(f'<g {fade(.9 + i * .12)}><text x="24" y="{y}"><tspan fill="{STATUS_COL[pr["status"]]}" class="{"pulse" if pr["status"] == "live" else ""}">● </tspan>'
                 f'<tspan fill="{P["title"]}" font-weight="bold">{esc(pr["name"].ljust(23))}</tspan><tspan fill="{P["fg"]}">{esc(pr["short"])}</tspan></text>'
                 f'<text x="{W - 22}" y="{y}" text-anchor="end" font-size="12" fill="{P["muted"]}">{esc(pr["status"])} · {esc(when)}</text></g>')
        y += 26
    b.append(f'<text {fade(1.5)} x="24" y="{y + 8}" fill="{P["muted"]}" font-size="12.5">↓ details for each project</text>')
    return card(y + 24, "\n".join(b))


def project(pr, prof):
    by = {r["name"]: r for r in prof["repos"]}
    r = by.get(pr["repo"]) if pr["repo"] else None
    w = 440
    o = [svg_open(w, 200, MONO), f'<rect x=".5" y=".5" width="{w - 1}" height="199" rx="12" fill="{P["bg"]}" stroke="{P["border"]}"/>',
         f'<text {fade(.1)} x="18" y="30"><tspan fill="{P["ok"]}">● </tspan><tspan fill="{P["title"]}" font-weight="bold">Read</tspan>'
         f'<tspan fill="{P["muted"]}">({esc(pr["slug"])}/README.md)</tspan></text>',
         f'<text {fade(.2)} x="{w - 18}" y="30" text-anchor="end" font-size="12" fill="{STATUS_COL[pr["status"]]}"><tspan class="{"pulse" if pr["status"] == "live" else ""}">●</tspan> {esc(pr["status"])}</text>',
         f'<text {fade(.3)} x="18" y="60" font-size="15" font-weight="bold" fill="{P["accent"]}">{esc(pr["name"])}</text>',
         f'<text {fade(.35)} x="18" y="82" font-size="12" fill="{P["fg"]}">{esc(pr["what"][:56])}</text>']
    for i, f in enumerate(pr["facts"]):
        o.append(f'<text {fade(.45 + i * .1)} x="18" y="{106 + i * 19}" font-size="12"><tspan fill="{P["muted"]}">⎿ </tspan><tspan fill="{P["fg"]}">{esc(f[:54])}</tspan></text>')
    for i, ic in enumerate(pr["stack"]):
        o.append(f'<image {fade(.8 + i * .05)} x="{18 + i * 28}" y="166" width="22" height="22" href="{icon(ic)}"/>')
    when = f"pushed {ago(r['pushedAt'])}" if r else "private · demo on request"
    o.append(f'<text {fade(.9)} x="{w - 18}" y="182" text-anchor="end" font-size="11.5" fill="{P["muted"]}">{esc(when)}</text>' + close())
    return "\n".join(o)


# ── /architecture ────────────────────────────────────────────────────────────
def architecture(which):
    diagram.ZONE = {"blue": P["sky"], "green": P["ok"], "orange": P["warn"], "violet": P["accent2"], "red": P["pink"], "teal": P["accent"], "yellow": P["warn"]}
    t = {"bg": P["bg"], "panel": P["panel"], "border": P["border"], "fg": P["fg"], "title": P["title"], "muted": P["muted"], "grid": "#151820"}
    inner = diagram.homelab(t, "dark")
    iw, ih = map(int, re.search(r'width="(\d+)" height="(\d+)"', inner).groups())
    scale = (W - 32) / iw
    top = 112
    inner = re.sub(r"^<svg[^>]*>", f'<svg x="16" y="{top}" width="{W - 32}" height="{ih * scale:.0f}" viewBox="0 0 {iw} {ih}">', inner, count=1)
    b = [agent_user(34, f"/architecture {which}", .1),
         agent_tool(72, "Diagram", f"{which} --flows live", "rendered below · arrows show traffic", .4),
         f'<g {fade(.7)}>{inner}</g>']
    return card(top + int(ih * scale) + 14, "\n".join(b))


# ── /career ──────────────────────────────────────────────────────────────────
def career(prof):
    b, y = [], 34
    b.append(agent_user(y, "/career", .1))
    y += 38
    b.append(agent_tool(y, "Read", "CHANGELOG.md", f"{len(CAREER)} entries · newest last", .4))
    y += 60
    for i, (when, what, det, st) in enumerate(CAREER):
        done = st == "done"
        mark, col = ("✔", P["ok"]) if done else ("◌", P["warn"])
        b.append(f'<g {fade(.7 + i * .2)}><text x="24" y="{y}"><tspan fill="{col}" font-weight="bold" class="{"" if done else "pulse"}">{mark} </tspan>'
                 f'<tspan fill="{P["accent2"]}">{esc(when.ljust(11))}</tspan><tspan fill="{P["title"]}" font-weight="bold">{esc(what)}</tspan></text>'
                 f'<text x="{24 + 13 * 8.4}" y="{y + 19}" font-size="12.5" fill="{P["muted"]}">{esc(det)}</text></g>')
        if i < len(CAREER) - 1:
            b.append(f'<line x1="29" y1="{y + 7}" x2="29" y2="{y + 30}" stroke="{P["accent2"]}" stroke-opacity=".6" '
                     f'{draw(.9 + i * .2, 23)}/>')
        y += 44
    return card(y - 4, "\n".join(b))


# ── /now ─────────────────────────────────────────────────────────────────────
def now(act):
    b, y = [], 34
    b.append(agent_user(y, "/now", .1))
    y += 38
    total = sum(d["total"] for d in act)
    b.append(agent_tool(y, "Bash", "git log --all-repos --since=2.weeks", f"{total} commits in 14 days · {len(act)} active repos", .4))
    y += 60
    peak = max((max(d["days"]) for d in act), default=1) or 1
    for i, d in enumerate(act):
        b.append(f'<g {fade(.7 + i * .15)}><text x="24" y="{y}"><tspan fill="{P["accent"]}" font-weight="bold">{esc(d["name"].ljust(16))}</tspan>'
                 f'<tspan fill="{P["muted"]}">{esc(d["lang"])}</tspan></text>')
        for k, n in enumerate(d["days"]):
            b.append(f'<rect {pop(1.0 + i * .15 + k * .04)} x="{300 + k * 14}" y="{y - 11}" width="11" height="11" rx="2" fill="{P["levels"][level(n, peak)]}"/>')
        b.append(f'<text x="{300 + 14 * 14 + 10}" y="{y}" font-size="12.5" fill="{P["fg"]}">{d["total"]} commits</text>'
                 f'<text x="{W - 22}" y="{y}" text-anchor="end" font-size="12" fill="{P["muted"]}">{esc(d["when"])}</text>'
                 f'<text x="44" y="{y + 19}" font-size="12.5" fill="{P["muted"]}">⎿  {esc(d["msg"][:88])}</text></g>')
        y += 46
    return card(y, "\n".join(b))


# ── /contact + fin de session ────────────────────────────────────────────────
def contact(prof):
    b, y = [], 34
    b.append(agent_user(y, "/contact", .1))
    y += 38
    b.append(agent_tool(y, "Read", "contact.json", "open to work", .4))
    y += 60
    rows = [("status", "open to work", P["ok"]), ("looking for", ME["looking"], P["title"]), ("where", ME["where"], P["title"]),
            ("languages", "French (native) · English (B1)", P["title"]), ("linkedin", "linkedin.com/in/maxime-truel", P["sky"]),
            ("email", "maxime.truel@proton.me", P["sky"])]
    for i, (k, v, c) in enumerate(rows):
        b.append(f'<text {fade(.7 + i * .08)} x="24" y="{y + i * 23}"><tspan fill="{P["muted"]}">{esc(k.ljust(13))}</tspan><tspan fill="{c}">{esc(v)}</tspan></text>')
    b.append(f'<circle class="pulse" cx="{24 + 13 * 8.4 + 112}" cy="{y - 5}" r="4.5" fill="{P["ok"]}"/>')
    y += len(rows) * 23 + 4
    return card(y, "\n".join(b))


def end(prof):
    b = [agent_user(34, "/exit", .1),
         f'<text {fade(.4)} x="24" y="76" fill="{P["muted"]}">Session ended · 7 commands · 12 tool calls · thanks for reading.</text>',
         f'<g {fade(.6)}><rect x="20" y="92" width="{W - 40}" height="34" rx="8" fill="{P["panel"]}" stroke="{P["border"]}"/>'
         f'<text x="34" y="114"><tspan fill="{P["accent"]}">› </tspan><tspan fill="{P["muted"]}">start a new session: linkedin.com/in/maxime-truel</tspan>'
         f'<tspan class="blink" fill="{P["fg"]}"> ▌</tspan></text></g>']
    return card(140, "\n".join(b))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", default="assets")
    a = ap.parse_args()
    prof = profile(a.user)
    os.makedirs(a.out, exist_ok=True)
    try:
        act = activity_data(a.user)
    except Exception as e:
        print(f"activité : {e}")
        act = []
    cards = {"session": session(prof), "stats": stats(prof), "stack": stack(prof), "projects": projects_list(prof),
             "archi-homelab": architecture("homelab"),
             "career": career(prof), "contact": contact(prof), "end": end(prof)}
    if act:
        cards["now"] = now(act)
    for pr in PROJECTS:
        cards[f"project-{pr['slug']}"] = project(pr, prof)
    for s in SECTIONS:
        cards[f"pill-{s}"] = pill(f"/{s}")
    for slug, ic, label in [("linkedin", "linkedin", "LinkedIn"), ("mail", "gmail", "Email"), ("github", "github", "GitHub"), ("cv", None, "Résumé")]:
        cards[f"btn-{slug}"] = pill(label, ic=ic)
    for n, s in cards.items():
        with open(os.path.join(a.out, f"{n}.svg"), "w", encoding="utf-8") as f:
            f.write(s)
    print(f"agent : {len(cards)} cartes")
