"""Night Studio Sleep - cinco aberturas de 1:30 (e cinco capas). Em todas, a cena apaga aos poucos ate a tela preta."""
import math, os, random
import cairocffi as cairo
from temas import TEMAS
W, H, DUR = 1920, 1080, 90
AQUI = os.path.dirname(os.path.abspath(__file__))
MODELOS = ["persiana", "cidade", "lua", "relogio", "horizonte"]
CREME, OURO, NOITE = (.98, .95, .88), (.93, .71, .37), (.022, .035, .09)
CHUVA = {"chuva", "trovao", "janela", "barraca", "carro", "tempestade", "chuvaforte", "mata", "trovaolonge", "chuvavento"}
BINAURAIS = {"delta", "teta", "deltamar", "delta_mix", "teta_mix"}
_marca = None

def mix(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b))
def suave(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def cor(som): return tuple(c / 255 for c in TEMAS[som][2])

def degrade(c, y0, y1, *cores):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for i, k in enumerate(cores): g.add_color_stop_rgb(i / (len(cores) - 1), *k)
    return g

def halo(c, x, y, r, k, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for i in range(9):
        q = i / 8; g.add_color_stop_rgba(q, *k, a * (1 - q) ** 2)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()

def texto(c, s, x, y, tam, k=CREME, forte=False, alinha="e", largura=None, esp=0):
    c.select_font_face("Poppins" if forte else "Poppins Light", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if forte else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(tam)
    lar = lambda: c.text_extents(s)[4] + esp * max(0, len(s) - 1)
    if largura and lar() > largura:
        tam *= largura / lar(); c.set_font_size(tam)
    x -= {"e": 0, "m": lar() / 2, "d": lar()}[alinha]
    c.set_source_rgb(*k)
    for ch in (s if esp else [s]):
        c.move_to(x, y); c.show_text(ch); x += c.text_extents(ch)[4] + esp

FRASE = ""   # frase da noite, definida pelo gerar.py
def frase(c, x, y, tam, largura, alinha="e", linhas=2, k=CREME):
    """Escreve a frase da noite em ate `linhas` linhas equilibradas; diminui a letra se nao couber."""
    if not FRASE: return
    ps = FRASE.split(); c.select_font_face("Poppins Light", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    while True:
        c.set_font_size(tam); mede = lambda s: c.text_extents(s)[4]
        if mede(FRASE) <= largura: ls = [FRASE]; break
        ops = [[" ".join(ps[:i]), " ".join(ps[i:])] for i in range(1, len(ps))]
        frases = [o for o in ops if o[0][-1] in ".,"]   # prefere quebrar na pontuacao
        ls = min(frases or ops, key=lambda o: max(map(mede, o)))
        if max(map(mede, ls)) > largura: ls = min(ops, key=lambda o: max(map(mede, o)))
        if linhas > 1 and max(map(mede, ls)) <= largura: break
        tam -= 2
    for i, s in enumerate(ls): texto(c, s, x, y + i * tam * 1.35, tam, k, alinha=alinha)

def contagem(c, t, x, y, tam, k=CREME, alinha="e", forte=True):
    """Algarismos em casas fixas: a contagem nao treme."""
    r = max(0, math.ceil(DUR - t)); s = f"{r // 60}:{r % 60:02d}"
    casas = [tam * .66 if ch != ":" else tam * .34 for ch in s]
    x -= {"e": 0, "m": sum(casas) / 2, "d": sum(casas)}[alinha]
    for ch, l in zip(s, casas):
        texto(c, ch, x + l / 2, y, tam, k, forte, "m"); x += l

def marca(c, x, y, alt, alinha="e"):
    global _marca
    if _marca is None: _marca = cairo.ImageSurface.create_from_png(os.path.join(AQUI, "marca.png"))
    e = alt / 420; x -= {"e": 0, "m": 500 * e, "d": 1000 * e}[alinha]
    c.save(); c.translate(x, y); c.scale(e, e); c.set_source_surface(_marca); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()

def onda(c, som, t, x, y, larg, alt, k):
    """Assinatura do som: cada familia tem o seu desenho."""
    if som in BINAURAIS:   # sem fone o binaural quase nao se ouve no celular
        texto(c, "Stereo headphones required", x + larg / 2, y - alt / 2 - 16 if y > 880 else y + alt / 2 + 40, 32, CREME, alinha="m")
    c.set_source_rgb(*k); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if som in CHUVA:
        r = random.Random(3)
        for i in range(int(larg / 16)):
            f = (r.random() + t * r.uniform(.5, .9)) % 1
            c.set_line_width(4); c.move_to(x + i * 16 + 6, y - alt / 2 + f * alt * .7); c.rel_line_to(-4, alt * .28); c.stroke()
    elif som in BINAURAIS or som[1:].isdigit() or som in ("mar", "riacho"):
        for j in range(2 if som in BINAURAIS or som in ("mar", "riacho") else 1):
            c.set_line_width(6 - 2 * j)
            for i in range(121):
                q = i / 120
                v = math.sin(q * (22 + 4 * j) - t * (1.6 + .3 * j) + j) * math.sin(math.pi * q)
                (c.line_to if i else c.move_to)(x + q * larg, y + v * alt * .42)
            c.stroke()
    elif som == "coracao":
        c.set_line_width(6); c.move_to(x, y)
        for i in range(1, 161):
            q = i / 160; z = (q * 3 - t * .35) % 1
            v = sum(a * math.exp(-((z - m) / s) ** 2) for a, m, s in ((-.9, .42, .02), (.5, .47, .02), (-.35, .62, .035)))
            c.line_to(x + q * larg, y + v * alt * .5)
        c.stroke()
    else:
        r = random.Random(som); n = int(larg / 15)
        for i in range(n):
            f = i / n
            env = {"violeta": f, "azul": .3 + .7 * f, "marrom": 1 - .8 * f, "rosa": 1 - .5 * f, "verde": math.exp(-((f - .5) / .22) ** 2)}.get(som, .75)
            h = alt * (.12 + env * (.45 + .3 * math.sin(t * r.uniform(1.2, 2.6) + r.random() * 6)))
            c.set_line_width(7); c.move_to(x + i * 15 + 4, y - h / 2); c.rel_line_to(0, h); c.stroke()

def chover(c, t, x0, x1, y1, k, a=.35):
    r = random.Random(8); c.set_line_width(2.5); c.set_source_rgba(*k, a)
    for _ in range(170):
        x = r.uniform(x0, x1); l = r.uniform(18, 52); y = (r.uniform(0, y1) + r.uniform(420, 800) * t) % (y1 + 60) - 60
        c.move_to(x, y); c.line_to(x - 5, min(y + l, y1))
    c.stroke()

def estrelas(c, a, ymax, semente=5):
    r = random.Random(semente)
    for _ in range(130):
        c.set_source_rgba(1, .96, .86, a * r.uniform(.25, .95)); c.arc(r.uniform(0, W), r.uniform(0, ymax), r.uniform(1, 2.8), 0, 7); c.fill()

def nome_de(som):
    a, b = TEMAS[som][0].split(" ", 1); return a, b.replace("HZ", "Hz")

# ---------- 1. a persiana fecha e tapa a luz do dia ----------
def persiana(c, som, t, p, capa):
    k = cor(som); a, b = nome_de(som)
    c.set_source_rgb(*NOITE); c.paint()
    x0, y0, x1, y1 = (980, 70, 1840, 1010) if not capa else (1080, 60, 1860, 1020)
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    c.set_source(degrade(c, y0, y1, mix(k, (.2, .3, .55), .45), mix(k, (1, .8, .55), .55), (1, .86, .62))); c.paint()
    halo(c, x0 + 560, 700, 520, (1, .95, .8), .95); c.set_source_rgb(1, .97, .88); c.arc(x0 + 560, 700, 92, 0, 7); c.fill()
    if som in CHUVA: chover(c, t, x0, x1, y1, (1, 1, 1), .6)
    n, passo = 20, (y1 - y0) / 20
    for i in range(n):
        q = suave((p * 1.25 - i / n * .25)); h = passo * (.20 + .84 * q); y = y0 + i * passo + (passo - h) / 2
        base = mix(mix((.16, .19, .32), k, .10), NOITE, .75 * p)
        c.set_source(degrade(c, y, y + h, mix(base, (1, .9, .7), .22 * (1 - p)), base)); c.rectangle(x0, y, x1 - x0, h); c.fill()
    for x in (x0 + 170, x1 - 170):
        c.set_source_rgba(.01, .02, .05, .8); c.set_line_width(5); c.move_to(x, y0); c.line_to(x, y1); c.stroke()
    c.restore()
    c.set_source_rgb(*mix(OURO, (.2, .16, .12), p * .7)); c.set_line_width(12); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.stroke()
    if capa:
        texto(c, a, 80, 380, 230, CREME, True, largura=930); texto(c, b, 80, 600, 230, k, True, largura=930)
        texto(c, "10 HOURS", 84, 755, 100, OURO, True); texto(c, "BLACK SCREEN", 84, 850, 72, CREME, True); marca(c, 60, 40, 130); return
    marca(c, 70, 60, 190); texto(c, a, 100, 385, 112, CREME, True, largura=800); texto(c, b, 100, 502, 112, k, True, largura=800)
    onda(c, som, t, 104, 568, 420, 60, k); frase(c, 100, 712, 46, 800); texto(c, "Black screen in", 100, 868, 40, OURO); contagem(c, t, 94, 1005, 145)

# ---------- 2. as janelas da cidade apagam uma a uma ----------
def _predios():
    r = random.Random(21); x, ps = -20, []
    while x < W:
        l = r.choice((110, 140, 170, 200)); ps.append((x, l, r.randrange(230, 560))); x += l + 8
    js = [(x + 20 + i * 30, H - h + 30 + j * 44) for x, l, h in ps for i in range((l - 24) // 30) for j in range((h - 40) // 44) if r.random() < .62]
    r.shuffle(js); return ps, js
PREDIOS, JANELAS = _predios()
def cidade(c, som, t, p, capa):
    k = cor(som); a, b = nome_de(som)
    c.set_source(degrade(c, 0, H, NOITE, mix(mix(k, NOITE, .62), NOITE, .8 * p), mix(mix(k, OURO, .25), NOITE, .45 + .5 * p))); c.paint()
    estrelas(c, .8, 620)
    if som in CHUVA: chover(c, t, 0, W, H, k, .45)
    r = random.Random(4)
    for i in range(16):
        c.set_source_rgb(*mix(mix(k, NOITE, .72), NOITE, .7 * p)); h = r.randrange(330, 640); c.rectangle(i * 125 - 20, H - h, 118, h); c.fill()
    for x, l, h in PREDIOS:
        c.set_source_rgb(.018, .027, .066); c.rectangle(x, H - h, l, h); c.fill()
    n = len(JANELAS)
    for i, (x, y) in enumerate(JANELAS):
        q = min(1, max(0, (1 - p * 1.06) * n - i + 1) / 2)
        if q > 0:
            c.set_source_rgba(*(OURO if i % 5 else mix(k, (1, 1, 1), .35)), .92 * q); c.rectangle(x, y, 17, 24); c.fill()
    if capa:
        g = cairo.LinearGradient(0, 0, 0, 860); g.add_color_stop_rgba(0, *NOITE, .7); g.add_color_stop_rgba(.75, *NOITE, .8); g.add_color_stop_rgba(1, *NOITE, 0)
        c.set_source(g); c.rectangle(0, 0, W, 860); c.fill()
        texto(c, f"{a} {b}", W / 2, 330, 250, CREME, True, "m", 1760); texto(c, "10 HOURS", W / 2, 520, 140, OURO, True, "m")
        texto(c, "BLACK SCREEN", W / 2, 640, 84, CREME, True, "m", esp=8); marca(c, W / 2, 20, 120, "m"); return
    marca(c, W - 60, 40, 180, "d"); contagem(c, t, 90, 270, 250); texto(c, "until black screen", 104, 345, 46, OURO); frase(c, 104, 428, 46, 1180, linhas=1)
    texto(c, f"{a} {b}", 1816, 330, 76, CREME, True, "d", 900); onda(c, som, t, 1396, 400, 420, 66, k)

# ---------- 3. a sombra cobre a lua ----------
_crateras = [(random.Random(i).uniform(-.75, .75), random.Random(i + 50).uniform(-.75, .75), random.Random(i + 90).uniform(.05, .17)) for i in range(22)]
def lua(c, som, t, p, capa):
    k = cor(som); a, b = nome_de(som); x, y, R = (1390, 540, 400) if capa else (960, 500, 320)
    c.set_source_rgb(.012, .016, .04); c.paint(); estrelas(c, .95, H, 9)
    halo(c, x, y, R * 2.3, k, .55 * (1 - p)); c.save(); c.arc(x, y, R, 0, 7); c.clip()
    claro = mix((1, .96, .87), k, .28); c.set_source_rgb(*claro); c.paint()
    for cx, cy, cr in _crateras:
        c.set_source_rgba(*mix(claro, k, .55), .35); c.arc(x + cx * R, y + cy * R, cr * R, 0, 7); c.fill()
    sx = x + R * 2.1 * (1 - suave(p * .98)) if not capa else x + R * .95
    g = cairo.RadialGradient(sx, y - 30, R * .97, sx, y - 30, R * 1.07); g.add_color_stop_rgba(0, .02, .028, .065, 1); g.add_color_stop_rgba(1, .02, .028, .065, 0)
    c.set_source(g); c.paint(); c.restore()
    c.set_source_rgba(*k, .30); c.set_line_width(2.5); c.arc(x, y, R, 0, 7); c.stroke()
    if som in CHUVA: chover(c, t, 0, W, H, k, .35)
    if capa:
        texto(c, a, 80, 420, 240, CREME, True, largura=960); texto(c, b, 80, 640, 240, k, True, largura=960)
        texto(c, "10 HOURS  BLACK SCREEN", 86, 780, 70, OURO, True, largura=900); marca(c, 60, 60, 140); return
    texto(c, a, 540, 490, 100, CREME, True, "d", 440); texto(c, b, 540, 595, 100, k, True, "d", 440)
    texto(c, "Black screen in", 1380, 430, 40, OURO); contagem(c, t, 1374, 575, 150); frase(c, W / 2, 112, 50, 1600, "m", 1)
    onda(c, som, t, 760, 900, 400, 60, k); marca(c, W / 2, 940, 120, "m")

# ---------- 4. noventa tracos de um relogio apagam, um por segundo ----------
def relogio(c, som, t, p, capa):
    k = cor(som); a, b = nome_de(som); x, y, R = (500, 540, 400) if capa else (560, 540, 450)
    c.set_source(degrade(c, 0, H, mix(mix(k, NOITE, .80), NOITE, p), NOITE)); c.paint(); halo(c, x, y, 760, k, .30 * (1 - p))
    if som in CHUVA: chover(c, t, 0, W, H, k, .30)
    el = 30 if capa else t; c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(90):
        an = -math.pi / 2 + i * 2 * math.pi / 90; q = min(1, max(0, i + 1 - el)); g = 60 if i % 15 == 0 else 38
        c.set_source_rgb(*mix((.09, .11, .19), mix(OURO, k, i / 90), q)); c.set_line_width(11 if i % 15 == 0 else 8)
        c.move_to(x + math.cos(an) * (R - g), y + math.sin(an) * (R - g)); c.line_to(x + math.cos(an) * R, y + math.sin(an) * R); c.stroke()
    if capa:
        texto(c, "10", x, y + 60, 330, CREME, True, "m"); texto(c, "HOURS", x, y + 180, 100, OURO, True, "m")
        texto(c, a, 990, 440, 220, CREME, True, largura=860); texto(c, b, 990, 650, 220, k, True, largura=860)
        texto(c, "BLACK SCREEN", 996, 780, 84, OURO, True); marca(c, 960, 60, 140); return
    texto(c, f"{a} {b}", x, 400, 62, k, True, "m", 620); contagem(c, t, x, 610, 210, alinha="m")
    texto(c, "black screen soon", x, 690, 42, OURO, alinha="m"); onda(c, som, t, x - 170, 780, 340, 60, k); marca(c, 1130, 180, 220); frase(c, 1150, 580, 62, 690)

# ---------- 5. o sol se poe atras das montanhas ----------
def horizonte(c, som, t, p, capa):
    k = cor(som); a, b = nome_de(som); q = suave(p)
    c.set_source(degrade(c, 0, 900, mix(mix(k, (.12, .14, .34), .6), NOITE, q), mix(mix(k, (.95, .5, .4), .5), NOITE, q * .96), mix((1, .78, .48), NOITE, q * .92))); c.paint()
    estrelas(c, q, 700, 2); sy = (560 if capa else 480) + 480 * q; sx = 1420 if capa else 960
    halo(c, sx, sy, 620, (1, .85, .6), .75 * (1 - q)); c.set_source_rgb(*mix((1, .95, .82), (.7, .35, .2), q)); c.arc(sx, sy, 130, 0, 7); c.fill()
    mar = som in ("mar", "riacho")
    for j in range(4):
        base = 700 + j * 100; k2 = mix(mix(k, NOITE, .35 + .18 * j), NOITE, q * .85); c.set_source_rgb(*k2); c.move_to(0, H)
        for i in range(0, W + 25, 24):
            if mar: v = 13 * math.sin(i * .012 + t * (.7 + .1 * j) + j * 2)
            else: v = -(70 - 8 * j) * math.sin(i * (.0031 + j * .0009) + j * 1.9) - 26 * math.sin(i * .011 + j * 3)
            c.line_to(i, base + v)
        c.line_to(W, H); c.fill()
    if som in CHUVA: chover(c, t, 0, W, H, (1, 1, 1), .28)
    if capa:
        texto(c, a, 80, 380, 250, CREME, True, largura=1100); texto(c, b, 80, 610, 250, CREME, True, largura=1100)
        texto(c, "10 HOURS", 84, 860, 130, OURO, True); texto(c, "BLACK SCREEN", 84, 980, 90, CREME, True); marca(c, W - 60, 40, 140, "d"); return
    texto(c, f"{a} {b}", W / 2, 190, 116, CREME, True, "m", 1300); frase(c, W / 2, 272, 48, 1500, "m", 1)
    onda(c, som, t, 90, 905, 360, 60, mix(k, CREME, .4)); marca(c, 60, 930, 130)
    texto(c, "Black screen in", 1830, 850, 40, OURO, alinha="d"); contagem(c, t, 1836, 1000, 160, alinha="d")

def quadro(modelo, som, t, capa=False):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    globals()[modelo](c, som, t, .34 if capa else min(1, t / (DUR - 2)), capa); s.flush(); return s

def pixels(modelo, som, t, capa=False):
    """Copia os pixels com a imagem ainda viva na memoria (sem isso o servidor pode travar)."""
    s = quadro(modelo, som, t, capa); b = bytes(s.get_data()); s.finish(); return b

def tem_sinal(som): return som in BINAURAIS or som[1:].isdigit() or som == "coracao"
def sinal(c, som, t, x0, x1, y, alt):
    """A onda do som, acesa na frente da lua: uma nas frequencias em Hz, duas que se cruzam nos binaurais, o pulso no batimento."""
    k = mix(cor(som), (1, 1, 1), .25); n = 240; duas = som in BINAURAIS
    ciclos = 3.2 if duas else 2.5 + 5 * min(1, int(som[1:]) / 888) if som[1:].isdigit() else 0
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(2 if duas else 1):
        q = [i / n for i in range(n + 1)]; cj = k if j == 0 else mix(OURO, (1, 1, 1), .2)
        if som == "coracao": v = [sum(a * math.exp(-(((x * 2 - t * .35) % 1 - m) / s) ** 2) for a, m, s in ((.12, .28, .03), (-.22, .385, .012), (1, .42, .016), (-.4, .455, .014), (.22, .62, .04))) for x in q]
        else: v = [math.sin(x * 2 * math.pi * (ciclos + .55 * j) - t * math.pi * (.4 + .1 * j)) for x in q]
        for larg, a in ((70, .07), (44, .12), (26, .28), (13, 1), (5, .9)):
            g = cairo.LinearGradient(x0, 0, x1, 0)
            for p, z in ((0, 0), (.16, 1), (.84, 1), (1, 0)): g.add_color_stop_rgba(p, *(cj if larg > 5 else (1, 1, 1)), a * z)
            c.set_source(g); c.set_line_width(larg)
            for x, w in zip(q, v): c.line_to(x0 + x * (x1 - x0), y - w * alt * (math.sin(math.pi * x) ** .6 if x < 1 else 0))
            c.stroke()

def sinal_video(som, seg, y, alt, arq, w=1080, h=1920, fps=30):
    """A onda em video transparente, para as versoes em pe. Repete sem emenda a cada 20 s."""
    import subprocess
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", "unpremultiply=inplace=1", "-c:v", "qtrle", "-pix_fmt", "argb", arq], stdin=subprocess.PIPE)
    for i in range(round(seg * fps)):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); sinal(cairo.Context(s), som, i / fps, 30, w - 30, y, alt); s.flush(); ff.stdin.write(bytes(s.get_data())); s.finish()
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("ffmpeg (onda)")
    return arq

def sinal_png(som, t, x0, x1, y, alt, arq):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); sinal(cairo.Context(s), som, t, x0, x1, y, alt); s.write_to_png(arq); return arq

def textos_janela(som, t, com_sinal=False):
    """Textos transparentes por cima da abertura 3D da janela."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); k = mix(cor(som), CREME, .25); a, b = nome_de(som)
    if com_sinal: c.push_group(); sinal(c, som, t, 900, 1900, 430, 120); c.pop_group_to_source(); c.paint_with_alpha(1 - .88 * suave((t / DUR - .2) / .75))   # apaga junto com a cena
    marca(c, 70, 60, 190); texto(c, a, 100, 375, 112, CREME, True, largura=800); texto(c, b, 100, 492, 112, k, True, largura=800)
    onda(c, som, t, 104, 556, 420, 54, k); frase(c, 100, 706, 44, 820)
    texto(c, "Black screen in", 100, 868, 40, OURO); contagem(c, t, 94, 1005, 145)
    s.flush(); r = bytes(s.get_data()); s.finish(); return r
