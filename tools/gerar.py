"""Gera os SVGs do README (assets/*.svg), claro e escuro.

Uso: python3 tools/gerar.py <pasta do carlosmirandd.github.io>
Precisa de fonttools, pillow e da fonte Inter instalada em FONTS.
O texto vira desenho (path) e as imagens vão embutidas, porque o GitHub
não carrega fonte nem imagem de fora dentro de um SVG.
"""
import base64, io, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

SITE = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
FONTS = "/usr/share/fonts/opentype/inter/"
_f = {}

THEMES = {
    "dark": dict(ink="#f5f5f7", mute="#9a9aa0", accent="#ffd23f", grad=["#ffd23f", "#ffb13d", "#ff8a3d"],
                 card="#161617", card2="#1d1d1f", line="#ffffff", lo=".12", tint=".30", glow=".16", hi="#8a8a90"),
    "light": dict(ink="#1d1d1f", mute="#6e6e73", accent="#7c3aed", grad=["#7c3aed", "#9d5cff", "#c26bff"],
                  card="#f5f5f7", card2="#f0f0f3", line="#000000", lo=".08", tint=".20", glow=".13", hi="#ffffff"),
}


def text(s, size, weight="Bold", track=-0.02, x=0, y=0):
    """Devolve (path, largura)."""
    if weight not in _f:
        _f[weight] = TTFont(FONTS + f"Inter-{weight}.otf")
    f = _f[weight]
    gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    pen, cx = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), x
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += gs[g].width * k + track * size
    return pen.getCommands(), cx - track * size - x


def uri(path, width):
    path = os.path.join(SITE, "img", path)
    if path.endswith(".svg"):
        return "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()
    im = Image.open(path).convert("RGBA")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=84, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def pixels(rows, colors, px):
    out = []
    for j, r in enumerate(rows):
        i = 0
        while i < len(r):
            n = 1
            while i + n < len(r) and r[i + n] == r[i]:
                n += 1
            if r[i] in colors:
                out.append(f'<rect x="{i*px:g}" y="{j*px:g}" width="{n*px:g}" height="{px:g}" fill="{colors[r[i]]}"/>')
            i += n
    return "".join(out)


BOMB = ["......ss", ".....f..", "..bbbf..", ".bbbbbb.", "bbhbbbbb", "bhbbbbbb", "bbbbbbbb", "bbbbbbbb", ".bbbbbb.", "..bbbb.."]


def hero(t):
    c = THEMES[t]
    W, H, CX, BASE, SIZE = 846, 392, 423, 196, 97
    words, T = ["software", "apps", "sites"], 12.0
    n, slot = len(words), 100 / len(words)
    pre, pw = text("eu crio", SIZE, track=-.045)
    gap, px = 21, 4
    css, body, xs = [], [], []
    for w in words:
        d, ww = text(w, SIZE, track=-.045)
        xs.append((d, ww, CX - (pw + gap + ww + 8 + 8 * px) / 2))
    # "eu crio" desliza para a frase continuar centrada
    k = []
    for i, (_, _, x) in enumerate(xs):
        k += [f"{i*slot+(3 if i else 0):.2f}%,{(i+1)*slot:.2f}%{{transform:translateX({x:.1f}px)}}"]
    css.append("@keyframes pre{" + "".join(k[:-1]) + f"{(n-1)*slot+3:.2f}%,97%{{transform:translateX({xs[-1][2]:.1f}px)}}100%{{transform:translateX({xs[0][2]:.1f}px)}}}}")
    css.append(f".pre{{transform:translateX({xs[0][2]:.1f}px);animation:pre {T}s cubic-bezier(.3,1.3,.5,1) infinite}}")
    # cada palavra ocupa um terço do ciclo: entra, o pavio queima, a bomba estoura e leva a palavra
    e = slot
    css.append(f"@keyframes word{{0%{{opacity:0;transform:translateY(26px)}}2.5%,{e-2.6:.2f}%{{opacity:1;transform:none}}{e-1.2:.2f}%,100%{{opacity:0;transform:scale(1.05)}}}}")
    css.append(f"@keyframes bomb{{0%,2%{{opacity:0;transform:translateY(-120px)}}2.1%{{opacity:1;transform:translateY(-120px)}}4.6%{{transform:none}}5.6%{{transform:translateY(-12px)}}6.6%,{e-12:.2f}%{{transform:none}}{e-10.5:.2f}%{{transform:scale(1.16)}}{e-9:.2f}%{{transform:none}}{e-7.5:.2f}%{{transform:scale(1.2)}}{e-6.2:.2f}%{{transform:none}}{e-5:.2f}%{{transform:scale(1.26)}}{e-4:.2f}%{{opacity:1;transform:none}}{e-3:.2f}%{{opacity:1;transform:scale(1.35)}}{e-2.99:.2f}%,100%{{opacity:0}}}}")
    css.append(f"@keyframes boom{{0%,{e-3.05:.2f}%{{opacity:0;transform:scale(.3)}}{e-3:.2f}%{{opacity:1;transform:scale(.45)}}{e-2:.2f}%{{opacity:1;transform:scale(1)}}{e-1:.2f}%{{opacity:.9;transform:scale(1.04)}}{e-.3:.2f}%,100%{{opacity:0;transform:scale(1.04)}}}}")
    css.append("@keyframes spark{50%{opacity:.25}}")
    css.append(f".w,.b,.x{{opacity:0;animation:word {T}s linear infinite both;transform-box:fill-box;transform-origin:center}}.w{{animation-timing-function:ease-out}}"
               f".b{{animation-name:bomb;transform-origin:50% 100%;animation-timing-function:ease-in-out}}.x{{animation-name:boom;animation-timing-function:steps(3,end)}}.s{{animation:spark .22s steps(2) infinite}}")
    flame = lambda th, le, col: f'<path d="M{-th} {-le}H{th}V{-th}H{le}V{th}H{th}V{le}H{-th}V{th}H{-le}V{-th}H{-th}Z" fill="{col}"/>'
    for i, (d, ww, x) in enumerate(xs):
        wx = x + pw + gap
        bx, by = round(wx + ww + 8), BASE - len(BOMB) * px + 1
        dl = f"animation-delay:{i*T/n - (.35 if i == 0 else 0):.2f}s"
        cls0 = " first" if i == 0 else ""
        bomb = pixels([r.replace("s", ".") for r in BOMB], {"b": c["ink"], "h": c["hi"], "f": "#a8743a"}, px)
        spark = pixels([r.replace("b", ".").replace("h", ".").replace("f", ".") for r in BOMB], {"s": "#ff8a3d"}, px)
        body.append(f'<g transform="translate({wx:.1f} {BASE})"><g class="w{cls0}" style="{dl}"><path d="{d}" fill="url(#g)"/></g></g>'
                    f'<g transform="translate({bx:.1f} {by:.1f})"><g shape-rendering="crispEdges" class="b{cls0}" style="{dl}">{bomb}<g class="s">{spark}</g></g></g>'
                    f'<g transform="translate({bx+4*px:.1f} {BASE-4*px:.1f})"><g class="x" style="{dl}">{flame(12,56,"#ff6a1f")}{flame(8,48,"#ffb13d")}{flame(3.5,38,"#fff3c4")}</g></g>')
    # dock com os ícones dos projetos
    icons = ["easybeach.webp", "acervif.webp", "inovaligas.webp", "alertabr.webp", "ifcar.svg"]
    s, g, pad = 60, 14, 14
    dw = len(icons) * s + (len(icons) - 1) * g + 2 * pad
    dx, dy = CX - dw / 2, 284
    dock = f'<rect x="{dx}" y="{dy}" width="{dw}" height="{s+2*pad}" rx="26" fill="{c["card2"]}" stroke="{c["line"]}" stroke-opacity="{c["lo"]}"/>'
    css.append("@keyframes hop{0%,14%,100%{transform:none}5%{transform:translateY(-9px) scale(1.2)}10%{transform:translateY(-3px) scale(1.07)}}"
               ".i{animation:hop 6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}")
    for i, ic in enumerate(icons):
        ix = dx + pad + i * (s + g)
        dock += (f'<g transform="translate({ix} {dy+pad})"><g class="i" style="animation-delay:{1+i*.16:.2f}s">'
                 f'<image width="{s}" height="{s}" href="{uri("logos/"+ic,150)}" clip-path="url(#r)"/></g></g>')
    # selo com a foto
    pd, pdw = text("carlos miranda · niterói, rj", 19, "Medium", -.012)
    ew = 32 + 10 + pdw + 8 + 20
    ex = CX - ew / 2
    pill = (f'<g transform="translate({ex:.1f} 28)"><rect width="{ew:.1f}" height="44" rx="22" fill="{c["card2"]}"/>'
            f'<image x="8" y="6" width="32" height="32" href="{uri("carlos.webp",96)}" clip-path="url(#a)" preserveAspectRatio="xMidYMid slice"/>'
            f'<path transform="translate(50 28.8)" d="{pd}" fill="{c["mute"]}"/></g>')
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}.first{opacity:1}}")
    a, b2, b3 = c["grad"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="eu crio software, apps e sites."><title>eu crio software, apps e sites.</title>'
            f'<style>{"".join(css)}</style><defs><linearGradient id="g"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b2}"/><stop offset="1" stop-color="{b3}"/></linearGradient>'
            f'<radialGradient id="l"><stop stop-color="{c["accent"]}" stop-opacity="{c["glow"]}"/><stop offset="1" stop-color="{c["accent"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="r"><rect width="{s}" height="{s}" rx="13.5"/></clipPath><clipPath id="a"><circle cx="24" cy="22" r="16"/></clipPath></defs>'
            f'<ellipse cx="{CX}" cy="150" rx="410" ry="150" fill="url(#l)"/>{pill}<g transform="translate(0 {BASE})"><path class="pre" d="{pre}" fill="{c["ink"]}"/></g>{"".join(body)}{dock}</svg>')


def tile(t, slug, name, icon, lines, tint, img, wide=False):
    c = THEMES[t]
    W, H, R = (846, 400, 30) if wide else (415, 440, 28)
    p, isz, ns, ls = (40, 60, 36, 25) if wide else (28, 48, 28, 21)
    nd, _ = text(name, ns, "Bold", -.03)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{name}"><title>{name}</title><defs>'
           f'<clipPath id="c"><rect width="{W}" height="{H}" rx="{R}"/></clipPath><clipPath id="r"><rect width="{isz}" height="{isz}" rx="{isz*.225:.1f}"/></clipPath>'
           f'<radialGradient id="t" cx="0" cy="0" r="1"><stop stop-color="{tint}" stop-opacity="{c["tint"]}"/><stop offset="1" stop-color="{tint}" stop-opacity="0"/></radialGradient></defs>'
           f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{c["card"]}"/><rect width="{W}" height="{H}" fill="url(#t)"/>']
    path, x, y, w = img
    im = Image.open(os.path.join(SITE, "img", path))
    out.append(f'<image x="{x}" y="{y}" width="{w}" height="{w*im.height/im.width:.0f}" href="{uri(path, int(w*1.9))}"/></g>')
    out.append(f'<g transform="translate({p} {p})"><image width="{isz}" height="{isz}" href="{uri("logos/"+icon,140)}" clip-path="url(#r)"/>'
               f'<path transform="translate({isz+14} {isz/2+ns*.36:.1f})" d="{nd}" fill="{c["ink"]}"/>')
    for j, l in enumerate(lines):
        d, lw = text(l, ls, "Medium", -.018)
        assert wide or lw <= W - 2 * p, (l, lw)
        out.append(f'<path transform="translate(0 {isz+ls*1.55+j*ls*1.34:.1f})" d="{d}" fill="{c["mute"]}"/>')
    out.append(f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{R-.5}" fill="none" stroke="{c["line"]}" stroke-opacity="{c["lo"]}"/></svg>')
    return "".join(out)


TILES = [
    ("easybeach", "EasyBeach", "easybeach.webp", ["Como está a praia", "antes de você sair", "de casa. iOS e Android,", "em todo o estado do Rio."], "#0ea5e9", ("dev/easybeach-mac.webp", 372, 66, 620), True),
    ("inovaligas", "Inova Ligas", "inovaligas.webp", ["Gestão de equipes e", "competições de inovação."], "#f97316", ("dev/inovaligas-phone.webp", 107, 176, 200)),
    ("acervif", "AcervIF", "acervif.webp", ["Provas, horários e avisos", "da engenharia do IFRJ."], "#10b981", ("dev/acervif-phone.webp", 92, 176, 232)),
    ("alertabr", "AlertaBR", "alertabr.webp", ["Alertas do INMET e fogo", "do INPE, num mapa ao vivo."], "#f5a524", ("dev/alertabr-phone.webp", 92, 176, 232)),
    ("ifcar", "IFCar", "ifcar.svg", ["Caronas solidárias para a", "comunidade do IFRJ."], "#22c55e", ("dev/ifcar-phone.webp", 107, 176, 200)),
]

for t in THEMES:
    files = {"hero": hero(t)}
    for x in TILES:
        files[x[0]] = tile(t, *x)
    for k, v in files.items():
        with open(os.path.join(OUT, f"{k}-{t}.svg"), "w") as fh:
            fh.write(v)
        print(k, t, len(v) // 1024, "KB")
