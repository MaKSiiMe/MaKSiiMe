"""Schéma d'architecture du homelab, façon archify : zones en pointillés, cartes icône + titre,
flux animés le long des flèches. ZONE est remplacé par l'appelant pour suivre la palette.
"""
from gh import esc, icon

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

ZONE = {   # couleur des zones, comme les groupes d'archify
    "blue": "#38bdf8", "green": "#34d399", "orange": "#fb923c", "violet": "#a78bfa",
    "red": "#f87171", "teal": "#2dd4bf", "yellow": "#facc15",
}

NODE_W, NODE_H = 150, 46


def node(t, x, y, title, sub, ic, color, delay, w=NODE_W):
    o = [f'<g class="n" style="animation-delay:{delay:.2f}s">',
         f'<rect x="{x}" y="{y}" width="{w}" height="{NODE_H}" rx="8" fill="{t["panel"]}" stroke="{color}" stroke-opacity=".75"/>']
    if ic.startswith("@"):   # pas d'icône : pastille avec initiales
        o.append(f'<rect x="{x + 8}" y="{y + 9}" width="28" height="28" rx="7" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-opacity=".6"/>'
                 f'<text x="{x + 22}" y="{y + 28}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="bold" fill="{color}">{esc(ic[1:])}</text>')
    else:
        o.append(f'<image x="{x + 8}" y="{y + 9}" width="28" height="28" href="{icon(ic)}"/>')
    o.append(f'<text x="{x + 44}" y="{y + 20}" font-family="{SANS}" font-size="13" font-weight="600" fill="{t["title"]}">{esc(title)}</text>')
    o.append(f'<text x="{x + 44}" y="{y + 35}" font-family="{SANS}" font-size="10.5" fill="{t["muted"]}">{esc(sub)}</text>')
    o.append("</g>")
    return "".join(o)


def zone(t, x, y, w, h, label, color, delay, glyph="▣"):
    return (f'<g class="n" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{color}" fill-opacity=".05" stroke="{color}" stroke-opacity=".8" stroke-dasharray="5 4"/>'
            f'<text x="{x + 12}" y="{y + 20}" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{color}">{glyph} {esc(label)}</text></g>')


def edge(t, pts, color, label=None, lpos=None, delay=0.0, flow=True, dashed=False):
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    dash = 'stroke-dasharray="5 4"' if dashed else ""
    o = [f'<g class="n" style="animation-delay:{delay:.2f}s">',
         f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity=".55" stroke-width="1.6" {dash} marker-end="url(#arrow)"/>']
    if flow:   # petits traits qui circulent dans le sens de la flèche
        o.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="3 18">'
                 f'<animate attributeName="stroke-dashoffset" from="42" to="0" dur="1.2s" repeatCount="indefinite"/></path>')
    if label:
        lx, ly = lpos or pts[len(pts) // 2]
        wl = 7 * len(label) + 12
        o.append(f'<rect x="{lx - wl / 2}" y="{ly - 10}" width="{wl}" height="18" rx="9" fill="{t["bg"]}" stroke="{t["border"]}"/>'
                 f'<text x="{lx}" y="{ly + 3}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{t["muted"]}">{esc(label)}</text>')
    o.append("</g>")
    return "".join(o)


def frame(t, w, h, title, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<defs>",
        f'<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{t["grid"]}" stroke-width="1"/></pattern>',
        f'<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{t["muted"]}"/></marker>',
        "</defs>",
        "<style>.n{opacity:0;animation:in .45s ease forwards}@keyframes in{to{opacity:1}}</style>",
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#grid)"/>',
        f'<text x="24" y="30" font-family="{SANS}" font-size="17" font-weight="700" fill="{t["title"]}">{esc(title[0])}</text>',
        f'<text x="24" y="50" font-family="{SANS}" font-size="12" fill="{t["muted"]}">{esc(title[1])}</text>',
        body,
        "</svg>",
    ])


def homelab(t, theme):
    W, H = 1040, 624
    Z = ZONE
    o = []
    # Zones
    o.append(zone(t, 24, 80, 190, 300, "Dev", Z["violet"], 0, "⌘"))
    o.append(zone(t, 250, 80, 600, 524, "Home server · Debian 13 · Docker", Z["blue"], .1, "◧"))
    o.append(zone(t, 270, 112, 170, 74, "GitOps", Z["teal"], .2, "↻"))
    o.append(zone(t, 460, 112, 370, 136, "Apps", Z["green"], .25, "◆"))
    o.append(zone(t, 460, 262, 370, 74, "Game servers", Z["orange"], .3, "▶"))
    o.append(zone(t, 270, 350, 560, 136, "Observability", Z["yellow"], .35, "◉"))
    o.append(zone(t, 270, 500, 560, 88, "Tools", Z["violet"], .4, "⚙"))
    o.append(zone(t, 886, 80, 130, 410, "Access · alerts", Z["red"], .15, "⇄"))
    # Cartes
    o.append(node(t, 44, 116, "git push", "from my laptop", "vscode", Z["violet"], .3, 150))
    o.append(node(t, 44, 206, "GitHub", "one stack per folder", "github", Z["violet"], .35, 150))
    o.append(node(t, 44, 296, "CI", "compose · configs · rules", "githubactions", Z["violet"], .4, 150))
    o.append(node(t, 280, 132, "Portainer", "polls Git every 5 min", "@Pt", Z["teal"], .45, 150))
    for i, (ti, su, ic) in enumerate([("VoxelPlace", "web ↔ Minecraft canvas", "nextjs"), ("PitWall", "Trackmania controller", "rust")]):
        o.append(node(t, 476 + i * 176, 140, ti, su, ic, Z["green"], .5 + i * .05, 166))
    for i, (ti, su, ic) in enumerate([("satisfactory-calc", "factory planner", "ts"), ("MLflow", "experiment tracking", "python")]):
        o.append(node(t, 476 + i * 176, 192, ti, su, ic, Z["green"], .6 + i * .05, 166))
    o.append(node(t, 476, 282, "Minecraft", "Paper · mc-router", "@Mc", Z["orange"], .7, 166))
    o.append(node(t, 652, 282, "Trackmania", "dedicated server", "@Tm", Z["orange"], .75, 166))
    for i, (ti, su, ic) in enumerate([("Prometheus", "metrics · rules", "prometheus"), ("Loki · Alloy", "container logs", "@Lk"),
                                      ("Grafana", "dashboards", "grafana")]):
        o.append(node(t, 284 + i * 182, 380, ti, su, ic, Z["yellow"], .8 + i * .05, 168))
    for i, (ti, su, ic) in enumerate([("Alertmanager", "routes alerts", "@Am"), ("Uptime Kuma", "probes", "@Ku"), ("cAdvisor", "per-container memory", "@cA")]):
        o.append(node(t, 284 + i * 182, 432, ti, su, ic, Z["yellow"], .95 + i * .05, 168))
    for i, (ti, ic) in enumerate([("Glance", "@Gl"), ("Backrest", "@Br"), ("Jellyfin", "@Jf")]):
        o.append(node(t, 284 + i * 182, 528, ti, ["home page", "restic backups", "media"][i], ic, Z["violet"], 1.1 + i * .05, 168))
    o.append(node(t, 896, 116, "Tailscale", "private access", "@Ts", Z["red"], .5, 110))
    o.append(node(t, 896, 196, "Funnel", "public apps", "@Fn", Z["red"], .55, 110))
    o.append(node(t, 896, 300, "Discord", "alerts", "discord", Z["red"], .6, 110))
    o.append(node(t, 896, 380, "healthchecks", "dead man's switch", "@Hc", Z["red"], .65, 110))
    # Flux
    c = t["muted"]
    o.append(edge(t, [(119, 162), (119, 204)], Z["violet"], delay=1.2))
    o.append(edge(t, [(119, 252), (119, 294)], Z["violet"], delay=1.25))
    o.append(edge(t, [(194, 229), (232, 229), (232, 155), (278, 155)], Z["teal"], "every 5 min", (232, 192), 1.3))
    o.append(edge(t, [(430, 155), (474, 163)], Z["green"], delay=1.35))
    o.append(edge(t, [(355, 178), (355, 260), (474, 305)], Z["orange"], delay=1.4))
    o.append(edge(t, [(355, 178), (355, 348)], Z["yellow"], delay=1.45))
    o.append(edge(t, [(830, 455), (866, 455), (866, 323), (894, 323)], Z["red"], "alerts", (866, 392), 1.5))
    o.append(edge(t, [(894, 139), (852, 139)], Z["red"], delay=1.55, dashed=True))
    o.append(edge(t, [(894, 219), (832, 219)], Z["red"], delay=1.6, dashed=True))
    return frame(t, W, H, ("homelab", "GitOps home server: every change is a reviewed PR, Portainer redeploys it"), "\n".join(o))
