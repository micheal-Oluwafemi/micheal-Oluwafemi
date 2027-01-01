"""Draws the animated README art. Standard library only.

showcase.svg (the banner) never changes. bento.svg is drawn from the public
contribution calendar, so .github/workflows/art.yml reruns this every day.
glyphs.json holds Hanken Grotesk and Onest (SIL Open Font License) as outlines.
"""
import base64, json, pathlib, re, urllib.request

USER = "micheal-Oluwafemi"
HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
GLYPHS = json.loads((HERE / "glyphs.json").read_text())
ORANGE, INK, LIGHT, DARK = "#FF6B3D", "#1B0B04", "#ECEEF1", "#23262E"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def width(s, size, font, track=0.0):
    return sum(GLYPHS[font][c][0] + track * 1000 for c in s) * size / 1000


def text(s, x, y, size, font, fill, track=0.0):
    """Outlined text with its baseline at y."""
    out, k = "", size / 1000
    for c in s:
        adv, d = GLYPHS[font][c]
        if d:
            out += f'<path transform="translate({n(x)} {n(y)}) scale({k:g})" d="{d}"/>'
        x += (adv + track * 1000) * k
    return f'<g fill="{fill}">{out}</g>'


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"' + (f' rx="{rx}"' if rx else "") + f" {extra}/>"


def kf(name, *steps):
    return f"@keyframes {name}{{" + "".join(f"{p}%{{{css}}}" for p, css in steps) + "}"


def webp(name):
    return "data:image/webp;base64," + base64.b64encode((HERE / "img" / f"{name}.webp").read_bytes()).decode()


def svg(w, h, label, css, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{css}'
            f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{defs}</defs>{body}</svg>")


def showcase():
    W, H, iw, ih, gap = 846, 430, 264, 138.6, 14
    names = ["veebeez", "makereel", "swish", "pamperbook", "swishhomes", "mediwise"]
    loop = len(names) * (ih + gap)
    defs = (f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath><clipPath id="shot"><rect width="{iw}" height="{ih}" rx="8"/></clipPath>'
            '<linearGradient id="fade"><stop offset=".49" stop-color="#101114"/><stop offset=".63" stop-color="#101114" stop-opacity="0"/></linearGradient>'
            + "".join(f'<image id="{s}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice" clip-path="url(#shot)" href="{webp(s)}"/>' for s in names))
    css = kf("up", (0, "transform:translateY(0)"), (100, f"transform:translateY(-{n(loop)}px)")) + kf("down", (0, f"transform:translateY(-{n(loop)}px)"), (100, "transform:translateY(0)"))
    wall = ""
    for col, (order, way, dur) in enumerate(((names, "up", 44), (names[3:] + names[:3], "down", 52))):
        shots = "".join(f'<use href="#{s}" y="{n(i * (ih + gap))}"/>' for i, s in enumerate(order * 2))
        wall += f'<g transform="translate({col * (iw + gap)} 0)"><g style="animation:{way} {dur}s linear infinite">{shots}</g></g>'
    T, cta = "#fff", "Start a project"

    def title(cls, x, name_y, name_size, y, size, lead):
        lines = "".join(text(s, x, y + i * lead, size, "hankenbold", T, -.035) for i, s in enumerate(("Full stack", "engineer for", "web and mobile")))
        return f'<g class="{cls}">{text("Micheal Oluwafemi", x + 2, name_y, name_size, "hanken", "#B4B8C2")}{lines}</g>'

    def button(cls, x, bottom, h, size, pad, gap, r, inset):
        nonlocal defs
        tw, cy = width(cta, size, "hankenbold", -.01), bottom - h / 2
        ax, q, t = x + pad + tw + gap + r, r * .3, 2 * r
        defs += f'<clipPath id="dot-{cls}"><circle cx="{n(ax)}" cy="{n(cy)}" r="{r}"/></clipPath>'
        arrow = f'<path d="M{n(ax - q)} {n(cy + q)}L{n(ax + q)} {n(cy - q)}M{n(ax - q * .7)} {n(cy - q)}H{n(ax + q)}V{n(cy + q * .7)}" fill="none" stroke="{INK}" stroke-width="{n(r * .12)}"/>'
        return (f'<g class="{cls}">{rect(x, bottom - h, pad + tw + gap + t + inset, h, T, n(h / 2))}{text(cta, x + pad, cy + size * .33, size, "hankenbold", "#101114", -.01)}<circle cx="{n(ax)}" cy="{n(cy)}" r="{r}" fill="{ORANGE}"/>'
                f'<g clip-path="url(#dot-{cls})"><g style="animation:go-{cls} 4s cubic-bezier(.7,0,.2,1) infinite">{arrow}<g transform="translate({-t} {t})">{arrow}</g></g></g></g>')
    buttons = button("wide", 36, 394, 56, 20, 24, 18, 22, 6) + button("phone", 20, 410, 42, 22, 14, 9, 17, 4)
    # media queries in an SVG image see the width it is shown at
    css += "".join(kf(f"go-{c}", (0, "transform:translate(0,0)"), (60, "transform:translate(0,0)"), (80, f"transform:translate({t}px,-{t}px)"), (100, f"transform:translate({t}px,-{t}px)")) for c, t in (("wide", 44), ("phone", 32)))
    css += ".phone{display:none}@media (max-width:560px){.wide{display:none}.phone{display:inline}}"
    body = (f'<g clip-path="url(#card)">{rect(0, 0, W, H, "#101114")}<g transform="translate(472 -190) rotate(12)">{wall}</g>{rect(0, 0, W, H, "url(#fade)")}'
            + title("wide", 36, 62, 20, 122, 54, 54) + title("phone", 20, 40, 23, 104, 59, 57)
            + buttons + "</g>")
    return svg(W, H, "Micheal Oluwafemi, full stack engineer for web and mobile. Start a project.", css, body, defs)


def contributions():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "readme-art"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    dates = {i: d for d, i in re.findall(r'data-date="([^"]+)" id="([^"]+)"', html)}
    tips = re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contribution', html)
    days = {dates[i]: 0 if c == "No" else int(c.replace(",", "")) for i, c in tips if i in dates}
    # if GitHub changes its markup, fail here and keep yesterday's picture
    assert len(days) > 360 and sum(days.values()) > 0, f"could not read the calendar ({len(days)} days)"
    return dict(sorted(days.items()))


def bento(days):
    counts = list(days.values())
    weeks = [sum(counts[i:i + 7]) for i in range(0, len(counts), 7)]  # the calendar starts on a Sunday
    total, active = sum(counts), sum(c > 0 for c in counts)
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    W, H = 846, 430
    css = [kf("grow", (0, "transform:scaleY(0)"), (100, "transform:scaleY(1)")), kf("show", (0, "opacity:.15"), (100, "opacity:1")),
           kf("float", (0, "transform:translateY(0)"), (50, "transform:translateY(-7px)"), (100, "transform:translateY(0)")), kf("belt", (0, "transform:translateX(0)"), (100, "transform:translateX(-3600px)"))]
    o = []

    def counter(value, x, y, size, fill):  # digits roll up once
        out, lh = "", size * 1.15
        for i, c in enumerate(value):
            w = GLYPHS["onestbold"][c][0] * size / 1000 - size * .035
            if c == ",":
                out += text(c, x, y, size, "onestbold", fill)
            else:
                end = n(int(c) * lh)
                name = f"n{c}x{size}"
                css.append(kf(name, (0, "transform:translateY(0)"), (100, f"transform:translateY(-{end}px)")))
                reel = "".join(text(str(q), x + (w - GLYPHS["onestbold"][str(q)][0] * size / 1000) / 2, y + q * lh, size, "onestbold", fill) for q in range(int(c) + 1))
                box = f"{n(x - 2)} {n(y - size * .84)} {n(w + 4)} {n(size * .94)}"
                bx, by, bw, bh = box.split()
                out += f'<svg x="{bx}" y="{by}" width="{bw}" height="{bh}" viewBox="{box}"><g style="transform:translateY(-{end}px);animation:{name} {n(1.3 + i * .25)}s cubic-bezier(.16,1,.3,1) both .2s">{reel}</g></svg>'
            x += w
        return out

    # the year
    o.append(rect(0, 0, 400, 346, ORANGE, 16) + counter(f"{total:,}", 24, 86, 82, INK) + text("contributions in the last 12 months", 26, 118, 18, "onest", INK))
    step = 400 / len(weeks)
    bars = "".join(rect(i * step, 346 - max(3, v / max(weeks) * 196), step - 1.8, max(3, v / max(weeks) * 196), INK, 0, f'style="transform-origin:0 346px;animation:grow .9s cubic-bezier(.16,1,.3,1) both {i * .025:.2f}s"') for i, v in enumerate(weeks))
    o.append(f'<g clip-path="url(#year)">{bars}</g>')

    # active days, one dot per day
    o.append(rect(410, 0, 213, 168, LIGHT, 16) + counter(str(active), 428, 56, 44, "#17181C") + text("active days", 429, 80, 16, "onest", "#4A4E58"))
    cell = 177 / len(weeks)
    o.append("".join(rect(428 + i // 7 * cell, 104 + i % 7 * 6.6, 2.5, 4.8, ORANGE if c else "#C9CDD5", 1) for i, c in enumerate(counts)))

    # best streak, one tick per day
    o.append(rect(410, 178, 213, 168, DARK, 16) + counter(str(best), 428, 234, 44, "#fff") + text("days, best streak", 429, 258, 16, "onest", "#B4B8C2"))
    w = 177 / best
    o.append("".join(rect(428 + i * w, 290, max(w - 2, .5), 34, ORANGE, 1, f'style="animation:show .4s both {.6 + i * 1.6 / best:.2f}s"') for i in range(best)))

    # the app
    o.append(rect(633, 0, 213, 346, "#E9C98C", 16) + text("Pamperbook", 651, 40, 24, "onestbold", "#2A1C07", -.03) + text("Live on the App Store", 652, 64, 16, "onest", "#2A1C07"))
    o.append(f'<g clip-path="url(#app)"><g style="animation:float 7s ease-in-out infinite"><rect x="658" y="96" width="163" height="300" rx="22" fill="#0D0D0F"/><image x="664" y="102" width="151" height="251.7" clip-path="url(#screen)" href="{webp("phone")}"/></g></g>')

    # the stack
    icons = re.sub(r"^\s*<svg[^>]*>|</svg>\s*$", "", (HERE / "stack.svg").read_text())
    o.append(rect(0, 356, W, 74, LIGHT, 16) + f'<g clip-path="url(#belt)"><g transform="translate(13 369) scale(.1875)" fill="none"><g style="animation:belt 40s linear infinite"><g id="row">{icons}</g><use href="#row" x="3600"/><use href="#row" x="7200"/></g></g></g>')
    defs = ('<clipPath id="year"><rect width="400" height="346" rx="16"/></clipPath><clipPath id="app"><rect x="633" width="213" height="346" rx="16"/></clipPath>'
            f'<clipPath id="screen"><rect x="664" y="102" width="151" height="300" rx="17"/></clipPath><clipPath id="belt"><rect y="356" width="{W}" height="74" rx="16"/></clipPath>')
    return svg(W, H, f"{total:,} contributions in the last 12 months, {active} active days, best streak {best} days", "".join(dict.fromkeys(css)), "".join(o), defs)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, art in (("showcase", showcase()), ("bento", bento(contributions()))):
        (OUT / f"{name}.svg").write_text(art)
        print(name, len(art) // 1024, "KB")
