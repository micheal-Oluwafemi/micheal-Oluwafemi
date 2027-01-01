"""Draws the animated README art. Standard library only.

showcase.svg (the banner) and deventra.svg never change. bento.svg is drawn from the public
contribution calendar and views.svg from the komarev counter, so .github/workflows/art.yml reruns this every day.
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
    buttons = button("wide", 36, 394, 56, 20, 24, 18, 22, 6) + button("phone", 14, 416, 42, 22, 14, 9, 17, 4)
    # media queries in an SVG image see the width it is shown at
    css += "".join(kf(f"go-{c}", (0, "transform:translate(0,0)"), (60, "transform:translate(0,0)"), (80, f"transform:translate({t}px,-{t}px)"), (100, f"transform:translate({t}px,-{t}px)")) for c, t in (("wide", 44), ("phone", 32)))
    css += ".phone{display:none}@media (max-width:560px){.wide{display:none}.phone{display:inline}}"
    body = (f'<g clip-path="url(#card)">{rect(0, 0, W, H, "#101114")}<g transform="translate(472 -190) rotate(12)">{wall}</g>{rect(0, 0, W, H, "url(#fade)")}'
            + title("wide", 36, 62, 20, 122, 54, 54) + title("phone", 14, 33, 23, 97, 60, 58)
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


def deventra():
    """What the Deventra code does today: wallet sign-in, ETH pricing, photos on IPFS, events saved on chain."""
    W, H, GOLD, GREY = 846, 430, "#E9C98C", "#B4B8C2"
    o, css, hold = [], [], "cubic-bezier(.65,0,.2,1)"

    # events join the chain one by one; cards 4-7 end where 0-3 began, so the loop has no seam
    step, top, kinds = 126, 134, ("Music", "Sport", "Food", "Art")
    line = f'fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"'
    icons = {
        "Music": f'<path d="M-9 13V-12L12 -16V9" {line}/><circle cx="-14" cy="13" r="5" fill="{INK}"/><circle cx="7" cy="9" r="5" fill="{INK}"/>',
        "Sport": f'<circle r="16" {line}/><path d="M-16 0H16M0 -16V16M-11 -11Q-2 0 -11 11M11 -11Q2 0 11 11" {line}/>',
        "Food": f'<path d="M-10 -16V16M-16 -16V-8Q-16 -3 -10 -3Q-4 -3 -4 -8V-16M10 16V-16Q3 -10 4 3H10" {line}/>',
        "Art": f'<path d="M0 -16A16 16 0 1 0 2 16Q7 15 4 10Q1 4 8 4H13Q16 4 16 0A16 16 0 0 0 0 -16Z" {line}/><circle cx="-7" cy="-3" r="2.6" fill="{INK}"/><circle cx="1" cy="-8" r="2.6" fill="{INK}"/><circle cx="-5" cy="6" r="2.6" fill="{INK}"/>',
    }
    css.append(kf("chain", (0, "transform:translateX(0)"), *((p, f"transform:translateX({-step * k}px)") for j in range(4) for p, k in ((25 * j + .01, j), (25 * j + 6, j + 1), (25 * j + 25, j + 1)))))
    cards = ""
    for i in range(8):
        kind, j = kinds[i % 4], i - 4
        land = seal = ""
        if j >= 0:
            q = 25 * j
            css.append(kf(f"land{j}", (0, "opacity:0;transform:translateY(-120px)"), (q + 5, "opacity:0;transform:translateY(-120px)"), (q + 11, "opacity:1;transform:none"), (100, "opacity:1;transform:none")))
            css.append(kf(f"seal{j}", (0, "opacity:0;transform:scale(.3)"), (q + 12, "opacity:0;transform:scale(.3)"), (q + 15, "opacity:1;transform:none"), (100, "opacity:1;transform:none")))
            land, seal = f'style="animation:land{j} 14s {hold} infinite"', f"animation:seal{j} 14s {hold} infinite;"
        cards += (f'<g transform="translate({20 + i * step} {top})"><g {land}>{rect(0, 0, 104, 118, "#fff", 12)}<path d="M0 72V12A12 12 0 0 1 12 0H92A12 12 0 0 1 104 12V72Z" fill="{(ORANGE, GOLD)[i % 2]}"/>'
                  f'<g transform="translate(52 36)">{icons[kind]}</g>{text(kind, 11, 102, 21, "onestbold", "#17181C", -.02)}</g>'
                  f'<g style="{seal}transform-origin:86px 95px"><path d="M-22 59H0" stroke="{ORANGE}" stroke-width="5"/><circle cx="86" cy="95" r="9" fill="{ORANGE}"/><path d="M82 95.300L85 98.300L90.500 92" fill="none" stroke="#fff" stroke-width="2.400"/></g></g>')
    o.append(rect(0, 0, 523, 276, "#101114", 16) + f'<g clip-path="url(#a)"><g style="animation:chain 14s {hold} infinite">{cards}</g></g>'
             + text("Deventra", 20, 62, 50, "onestbold", "#fff", -.035) + text("Events saved on the blockchain", 22, 98, 22, "onest", GREY))

    # the entry fee, converted to five currencies
    money, lh = ("USD", "NGN", "EUR", "GBP", "JPY"), 70
    css.append(kf("rate", *((p, f"transform:translateY({-lh * k}px)") for k in range(5) for p, k in ((20 * k, k), (20 * k + 15, k))), (100, f"transform:translateY({-lh * 5}px)")))
    css.append(kf("turn", (0, "transform:none"), (75, "transform:none"), (87, "transform:scaleX(0)"), (100, "transform:none")))
    reel = "".join(text(c, 693, 158 + k * lh, 52, "onestbold", "#17181C", -.035) for k, c in enumerate(money + money[:1]))
    gem = "".join(f'<path d="{d}" fill="{f}"/>' for d, f in (("M0 -52L-31 0L0 18Z", "#5B6070"), ("M0 -52L31 0L0 18Z", "#23262E"), ("M0 26L-31 8L0 52Z", "#5B6070"), ("M0 26L31 8L0 52Z", "#23262E")))
    o.append(rect(533, 0, 313, 210, LIGHT, 16) + text("Priced in ETH", 553, 44, 26, "onestbold", "#17181C", -.03)
             + f'<g transform="translate(594 138)"><g style="animation:turn 2s {hold} infinite">{gem}</g></g>'
             f'<path d="M644 130H672L664 122M672 148H644L652 156" fill="none" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<svg x="688" y="108" width="150" height="62" viewBox="688 108 150 62"><g style="animation:rate 10s {hold} infinite">{reel}</g></svg>')

    # one photo, split across the network and put back together
    px, py, pw, ph = 553, 290, 124, 108
    nodes = ((722, 300), (806, 290), (742, 390), (818, 372))
    scene = (f'<g id="scene">{rect(px, py, pw, ph, "#FFE3C2")}<circle cx="{px + 88}" cy="{py + 34}" r="15" fill="{ORANGE}"/><path d="M{px} {py + 84}L{px + 40} {py + 38}L{px + 74} {py + 78}L{px + 94} {py + 60}L{px + pw} {py + 90}V{py + ph}H{px}Z" fill="{INK}"/></g>')
    wires = "".join(f"M{nodes[a][0]} {nodes[a][1]}L{nodes[b][0]} {nodes[b][1]}" for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (0, 3)))
    bits = ends = ""
    for k, (nx, ny) in enumerate(nodes):
        x, y = px + k % 2 * pw / 2, py + k // 2 * ph / 2
        cx, cy = x + pw / 4, y + ph / 4
        ends += f'<clipPath id="bit{k}"><rect x="{n(x)}" y="{n(y)}" width="{n(pw / 2)}" height="{n(ph / 2)}"/></clipPath>'
        away, d = f"transform:translate({n(nx - cx)}px,{n(ny - cy)}px) scale(.52)", k * 3
        css.append(kf(f"bit{k}", (0, "transform:none"), (12 + d, "transform:none"), (28 + d, away), (62 + d, away), (78 + d, "transform:none"), (100, "transform:none")))
        bits += f'<g style="transform-origin:{n(cx)}px {n(cy)}px;animation:bit{k} 8s {hold} infinite"><g clip-path="url(#bit{k})"><use href="#scene"/></g></g>'
    o.append(rect(533, 220, 313, 210, ORANGE, 16) + text("Photos kept on IPFS", 553, 264, 26, "onestbold", INK, -.03)
             + f'<path d="{wires}" stroke="{INK}" stroke-width="2.5" opacity=".45" fill="none"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="7" fill="{INK}"/>' for x, y in nodes)
             + f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 5" opacity=".45"/>{bits}')

    # signing in
    css += [kf("hand", (0, "transform:translate(70px,60px)"), (22, "transform:none"), (28, "transform:scale(.84)"), (34, "transform:none"), (60, "transform:none"), (80, "transform:translate(70px,60px)"), (100, "transform:translate(70px,60px)")),
            kf("ask", (0, "opacity:1"), (30, "opacity:1"), (34, "opacity:0"), (90, "opacity:0"), (96, "opacity:1"), (100, "opacity:1")),
            kf("yes", (0, "opacity:0"), (30, "opacity:0"), (34, "opacity:1"), (90, "opacity:1"), (96, "opacity:0"), (100, "opacity:0"))]
    bx, by, bw, bh = 272, 326, 231, 64
    a, b = "Connect wallet", "Connected"
    aw, bw2 = width(a, 24, "onestbold", -.02), width(b, 24, "onestbold", -.02)
    o.append(rect(0, 286, 523, 144, GOLD, 16) + text("Your wallet", 20, 350, 30, "onestbold", "#2A1C07", -.03) + text("is your login", 20, 386, 30, "onestbold", "#2A1C07", -.03)
             + f'<g clip-path="url(#d)"><g style="animation:ask 6s infinite">{rect(bx, by, bw, bh, "#17181C", 32)}{text(a, bx + (bw - aw) / 2, by + 40, 24, "onestbold", "#fff", -.02)}</g>'
             f'<g opacity="0" style="animation:yes 6s infinite">{rect(bx, by, bw, bh, "#fff", 32)}<circle cx="{n(bx + (bw - bw2 - 36) / 2 + 13)}" cy="{by + 32}" r="13" fill="{ORANGE}"/><path transform="translate({n(bx + (bw - bw2 - 36) / 2 + 13)} {by + 32})" d="M-6 .5L-1.500 5L6.500 -4.500" fill="none" stroke="#fff" stroke-width="3"/>{text(b, bx + (bw - bw2 - 36) / 2 + 36, by + 40, 24, "onestbold", "#17181C", -.02)}</g>'
             f'<g transform="translate(462 372)"><g style="animation:hand 6s {hold} infinite"><path d="M0 0V30L8 23L13.500 35L19.500 32L14 20.500H24Z" fill="#fff" stroke="#17181C" stroke-width="2.500" stroke-linejoin="round"/></g></g></g>')
    defs = '<clipPath id="a"><rect width="523" height="276" rx="16"/></clipPath><clipPath id="d"><rect y="286" width="523" height="144" rx="16"/></clipPath>' + ends + scene
    return svg(W, H, "Deventra: events saved on the blockchain, priced in ETH, photos kept on IPFS, and your wallet is your login", "".join(css), "".join(o), defs)


def profile_views():
    """The running total, or None when the counter is down, which keeps yesterday's picture."""
    try:
        req = urllib.request.Request(f"https://komarev.com/ghpvc/?username={USER.lower()}", headers={"User-Agent": "readme-art"})
        found = re.findall(r">([\d,]+)</text>", urllib.request.urlopen(req, timeout=30).read().decode())
        return int(found[-1].replace(",", ""))
    except (OSError, IndexError) as e:
        print(f"::warning::could not read profile views: {e!r}")


def views(count):
    W, H, cell, tall, gap = 846, 112, 56, 76, 6
    css, o, value = [], [], f"{count:,}"
    x = W - 18 - sum(20 if c == "," else cell + gap for c in value) + gap
    for i, c in enumerate(value):
        if c == ",":
            o.append(text(c, x - 1, 78, 46, "onestbold", "#17181C"))
            x += 20
            continue
        # the strip sits at the foot of the page, so the digits roll again every 9s instead of once on load
        end, a = f"transform:translateY(-{(int(c) + 10) * tall}px)", i * 2
        css.append(kf(f"d{i}", (0, "transform:none"), (a + .01, "transform:none"), (a + 16, end), (100, end)))
        reel = "".join(text(str(q % 10), x + (cell - width(str(q % 10), 50, "onestbold")) / 2, 74 + q * tall, 50, "onestbold", "#fff") for q in range(int(c) + 11))
        o.append(rect(x, 18, cell, tall, "#17181C", 10) + f'<svg x="{n(x)}" y="18" width="{cell}" height="{tall}" viewBox="{n(x)} 18 {cell} {tall}"><g style="{end};animation:d{i} 9s cubic-bezier(.16,1,.3,1) infinite">{reel}</g></svg>')
        x += cell + gap
    return svg(W, H, f"{value} profile views", "".join(css), rect(0, 0, W, H, LIGHT, 16) + text("Profile views", 24, 68, 36, "onestbold", "#17181C", -.03) + "".join(o))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, art in (("showcase", showcase()), ("deventra", deventra()), ("bento", bento(contributions())), ("views", (seen := profile_views()) and views(seen))):
        if not art:
            continue
        (OUT / f"{name}.svg").write_text(art)
        print(name, len(art) // 1024, "KB")
