"""Draws the animated README art. Standard library only.

banner.svg never changes. contributions.svg is drawn from the public
contribution calendar, so .github/workflows/art.yml reruns this every day.
glyphs.json holds Inter (SIL Open Font License) as outlines.
"""
import json, pathlib, re, urllib.request

USER = "micheal-Oluwafemi"
HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())
INK, PAPER, MUTED, BLUE = "#000", "#F2EFEA", "#9A9CA6", "#455CE9"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def text(s, x, y, size, font="text", track=0.0, fill=""):
    """Outlined text with its baseline at y. Returns (svg, end x)."""
    out, k = "", size / 1000
    for c in s:
        adv, d = GLYPHS[font][c]
        if d:
            out += f'<path transform="translate({n(x)} {n(y)}) scale({k:g})" d="{d}"/>'
        x += (adv + track * 1000) * k
    return f'<g fill="{fill}">{out}</g>' if fill else out, x


def kf(name, *steps):
    return f"@keyframes {name}{{" + "".join(f"{p}%{{{css}}}" for p, css in steps) + "}"


def svg(w, h, label, css, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{css}'
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
            f'<defs>{defs}</defs><rect width="{w}" height="{h}" rx="24" fill="{INK}"/>{body}</svg>')


def banner():
    W, H, LH, SIZE = 1280, 500, 170, 150
    css, o = [], []
    o.append(text("Micheal Oluwafemi", 74, 122, 36, fill=MUTED)[0])
    css.append(kf("roll", (0, "transform:translateY(0)"), (26, "transform:translateY(0)"), (33, f"transform:translateY(-{LH}px)"), (59, f"transform:translateY(-{LH}px)"),
                  (66, f"transform:translateY(-{2 * LH}px)"), (92, f"transform:translateY(-{2 * LH}px)"), (100, f"transform:translateY(-{3 * LH}px)")))
    words = "".join(text(w, 68, 272 + i * LH, SIZE, "display", -.035)[0] for i, w in enumerate(("Full Stack", "Mobile", "Product", "Full Stack")))
    o.append(f'<g clip-path="url(#word)" fill="{PAPER}"><g style="animation:roll 12s cubic-bezier(.76,0,.24,1) infinite">{words}</g></g>')
    o.append(text("Engineer", 68, 418, SIZE, "display", -.035, PAPER)[0])

    # a stack in exploded view: interface, services, data
    cx, top, gap = 985, 72, 104
    iso = lambda x, y: (cx + (x - y) * 1.5, top + (x + y) * .75)
    pts = lambda *ps: " ".join(f"{n(a)},{n(b)}" for a, b in (iso(*p) for p in ps))
    poly = lambda ps, a: f'<polygon points="{pts(*ps)}" {a}/>'
    line = lambda ps, a: f'<polyline points="{pts(*ps)}" fill="none" {a}/>'
    box = lambda x, y, w, h: ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    faint, soft = 'stroke="#5F74F2" stroke-width="1.5" opacity=".55"', "#8E9DF7"
    css += [kf("glow", (0, "opacity:.25"), (50, "opacity:1"), (100, "opacity:.25")), kf("flow", (0, "stroke-dashoffset:40"), (100, "stroke-dashoffset:0")),
            kf("down", (0, "transform:translateY(0);opacity:0"), (12, "opacity:1"), (88, "opacity:1"), (100, f"transform:translateY({2 * gap}px);opacity:0")),
            kf("up", (0, f"transform:translateY({2 * gap}px);opacity:0"), (12, "opacity:1"), (88, "opacity:1"), (100, "transform:translateY(0);opacity:0"))]

    ui = (poly(box(12, 14, 50, 72), f'fill="{PAPER}"') + line(((12, 24), (62, 24)), f'stroke="{INK}" stroke-width="1.5" opacity=".35"')
          + poly(box(18, 31, 38, 22), f'fill="{BLUE}"') + "".join(poly(box(18 + i * 13.5, 60, 11, 18), f'fill="#B9C3FB" style="animation:glow 4s ease-in-out infinite {n(i * .5)}s"') for i in range(3))
          + poly(box(70, 38, 20, 48), f'fill="{PAPER}"') + poly(box(73, 44, 14, 14), f'fill="{BLUE}"') + poly(box(73, 64, 14, 5), 'fill="#B9C3FB"') + poly(box(73, 73, 14, 5), 'fill="#B9C3FB"'))
    nodes = ((22, 24), (22, 76), (52, 50), (80, 22), (80, 78))
    links = "".join(line((a, nodes[2]), f'stroke="{soft}" stroke-width="2" stroke-dasharray="6 4" style="animation:flow 2.4s linear infinite"') for a in nodes if a != nodes[2])
    api = links + "".join(poly(box(x - s, y - s, 2 * s, 2 * s), f'fill="{f}"') for (x, y), s, f in ((nodes[0], 8, soft), (nodes[1], 8, soft), (nodes[3], 8, soft), (nodes[4], 8, soft), (nodes[2], 12, BLUE)))
    data = "".join(poly(box(12 + c * 19.5, 14 + r * 15, 16, 10), f'fill="{BLUE}" style="animation:glow 5s ease-in-out infinite {n(-((c * 7 + r * 3) % 11) * .45)}s"') for r in range(5) for c in range(4))

    layers = []
    for i, (name, art) in enumerate((("Interface", ui), ("Services", api), ("Data", data))):
        y, closed = i * gap, (1 - i) * (gap - 14)
        css.append(kf(f"open{i}", (0, f"transform:translateY({y + closed}px)"), (100, f"transform:translateY({y}px)")))
        css.append(kf(f"float{i}", (0, "transform:translateY(0)"), (50, f"transform:translateY({(-5, 0, 5)[i]}px)"), (100, "transform:translateY(0)")))
        plate = poly(box(0, 0, 100, 100), 'fill="#0C1130" fill-opacity=".92" stroke="#455CE9" stroke-width="1.5"')
        edge = f'<path d="M{cx - 150} {top + 75}V{top + 82}L{cx} {top + 157}L{cx + 150} {top + 82}V{top + 75}L{cx} {top + 150}Z" fill="#26348F"/>'
        label = f'<g style="animation:fade .8s ease-out both 1.5s">{text(name, cx + 168, top + 82, 20, fill=MUTED)[0]}</g>'
        layers.append(f'<g style="transform:translateY({y}px);animation:open{i} 1.6s cubic-bezier(.16,1,.3,1) both .2s"><g style="animation:float{i} 7s ease-in-out infinite 1.8s">{edge}{plate}{art}{label}</g></g>')
    css.append(kf("fade", (0, "opacity:0"), (100, "opacity:1")))
    rails = "".join(f'<path d="M{x} {top + y}v{2 * gap}" {faint} stroke-dasharray="2 6"/>' for x, y in ((cx - 150, 78), (cx + 150, 78)))
    sparks = "".join(f'<circle cx="{x}" cy="{top + y}" r="4" fill="{PAPER}" opacity="0" style="animation:{d} 3.6s ease-in-out infinite {t}s"/>' for x, y, d, t in ((cx - 150, 78, "down", 2), (cx + 150, 78, "up", 3.8)))
    o += layers[::-1] + [f'<g style="animation:fade 1s both 1.4s">{rails}</g>', sparks]
    return svg(W, H, "Micheal Oluwafemi. Full stack, mobile and product engineer.", "".join(css), "".join(o), f'<clipPath id="word"><rect y="142" width="820" height="136"/></clipPath>')


def contributions():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "readme-art"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    dates = {i: d for d, i in re.findall(r'data-date="([^"]+)" id="([^"]+)"', html)}
    tips = re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contribution', html)
    days = {dates[i]: 0 if c == "No" else int(c.replace(",", "")) for i, c in tips if i in dates}
    # if GitHub changes its markup, fail here and keep yesterday's picture
    assert len(days) > 360 and sum(days.values()) > 0, f"could not read the calendar ({len(days)} days)"
    return dict(sorted(days.items()))


def mix(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))


def chart(days):
    W, H = 1280, 560
    items = list(days.items())
    weeks = [items[i:i + 7] for i in range(0, len(items), 7)]  # the calendar starts on a Sunday
    total, active, high = sum(days.values()), sum(c > 0 for c in days.values()), max(days.values())
    best = run = 0
    for c in days.values():
        run = run + 1 if c else 0
        best = max(best, run)

    css = [kf("enter", (0, "transform:translateY(26px);opacity:0"), (100, "transform:none;opacity:1")),
           kf("wave", (0, "transform:translateY(0)"), (6, "transform:translateY(-7px)"), (14, "transform:translateY(0)"), (100, "transform:translateY(0)")),
           kf("fade", (0, "opacity:0"), (100, "opacity:1"))]
    o = []
    wx, wy, dx, dy, s = 1054 / len(weeks), -5, 9.5, 6.2, .84  # one week step, one day step, tile size
    P = lambda a, b, h=0: f"{n(74 + a * wx + b * dx)},{n(462 + a * wy + b * dy - h)}"
    for i in reversed(range(len(weeks))):  # far to near
        b = ""
        for j, (_, c) in enumerate(weeks[i]):
            t = (c / high) ** .5  # square root keeps quiet days visible next to the busiest
            h = 3 if not c else 6 + t * 140
            face = "#1B1D26" if not c else PAPER if c == high else mix("#2F43C4", "#A3B0FF", t)
            l, r, a, e = i, i + s, j, j + s
            b += (f'<path fill="{mix(face, "#000000", .28)}" d="M{P(l, e)}L{P(r, e)}L{P(r, e, h)}L{P(l, e, h)}Z"/>'
                  f'<path fill="{mix(face, "#000000", .58)}" d="M{P(l, a)}L{P(l, e)}L{P(l, e, h)}L{P(l, a, h)}Z"/>'
                  f'<path fill="{face}" d="M{P(l, a, h)}L{P(r, a, h)}L{P(r, e, h)}L{P(l, e, h)}Z"/>')
        o.append(f'<g style="animation:enter .9s cubic-bezier(.16,1,.3,1) both {n(i * .025)}s"><g style="animation:wave 9s ease-in-out infinite {2.5 + i * .05:.2f}s">{b}</g></g>')

    months = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".title().split()
    for i, wk in enumerate(weeks):  # label the week that holds the 1st
        first = next((d for d, _ in wk if d.endswith("-01")), None)
        if first and i < len(weeks) - 1:
            o.append(f'<g style="animation:fade .8s both {n(.4 + i * .025)}s">{text(months[int(first[5:7]) - 1], 74 + i * wx + 7 * dx, 462 + i * wy + 7 * dy + 24, 19, fill=MUTED)[0]}</g>')

    # counters roll up once
    def counter(value, x, y, size):
        out, lh, w = "", size * 1.1, size * .63
        for i, c in enumerate(value):
            if c == ",":
                out += text(c, x - size * .02, y, size, "display")[0]
                x += size * .25
                continue
            nm = f"n{c}x{n(size).replace('.', '_')}"
            css.append(kf(nm, (0, "transform:translateY(0)"), (100, f"transform:translateY(-{n(int(c) * lh)}px)")))
            reel = "".join(text(str(q), x + (w - GLYPHS["display"][str(q)][0] * size / 1000) / 2, y + q * lh, size, "display")[0] for q in range(int(c) + 1))
            out += (f'<svg x="{n(x)}" y="{n(y - size * .8)}" width="{n(w)}" height="{n(size * .88)}" viewBox="{n(x)} {n(y - size * .8)} {n(w)} {n(size * .88)}">'
                    f'<g style="transform:translateY(-{n(int(c) * lh)}px);animation:{nm} {n(1.4 + i * .25)}s cubic-bezier(.16,1,.3,1) both .2s">{reel}</g></svg>')
            x += w
        return f'<g fill="{PAPER}">{out}</g>', x
    o.append(counter(f"{total:,}", 68, 152, 124)[0] + text("contributions in the last 12 months", 74, 196, 26, fill=MUTED)[0])
    x = 74
    for value, label in ((active, "active days"), (best, "-day best streak")):
        body, x = counter(str(value), x, 256, 36)
        label, x = text(label, x + (1 if label[0] == "-" else 9), 256, 26, fill=MUTED)
        o.append(body + label)
        x += 44
    return svg(W, H, f"{total:,} contributions in the last 12 months, {active} active days, {best}-day best streak", "".join(dict.fromkeys(css)), "".join(o))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, art in (("banner", banner()), ("contributions", chart(contributions()))):
        (OUT / f"{name}.svg").write_text(art)
        print(name, len(art) // 1024, "KB")
