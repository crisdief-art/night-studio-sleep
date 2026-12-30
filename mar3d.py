"""Visual da lua gigante no mar com lanternas (pedido em 27/12/2026), igual nas chamadas e nos videos longos. Cenas em Three.js: abertura/mar.html e abertura/tempo.html."""
import os
import numpy as np
from temas import TEMAS
PASTA_3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abertura")
RGB = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"

RUIDOS = ("marrom", "rosa", "branco", "verde", "cinza", "azul", "violeta")
ONDAS = tuple(s for s in TEMAS if s[1:].isdigit() or s.startswith(("delta", "teta")) or s == "coracao")
TOM = {"marrom": (150, 92, 58), "rosa": (235, 135, 170), "violeta": (150, 110, 225), "verde": (115, 190, 130), "azul": (95, 140, 225), "cinza": (150, 152, 158), "branco": (240, 242, 250)}
FORCA = {"marrom": .92, "cinza": .66, "branco": 1.12}
def pintar(f, som, lua=False):
    """Ceu e mar pegam a cor do som; lua e lanternas (tons quentes) ficam como sao. f: 0 a 1, ultimo eixo r, g, b."""
    k = np.array(TEMAS[som][2], float); k /= k.max(); forca = .12 + .50 * float(np.clip((k[2] - .35) / .35, 0, 1)); k = .22 + .78 * k;   # cor quente quase nao pinta o ceu: ficaria cinza
    luz = np.array([.2126, .7152, .0722]); l = (f @ luz)[..., None]
    alvo = np.clip(l * k / (k @ luz), 0, 1); w = np.clip((f[..., 2:] - f[..., :1]) / .11, 0, 1); w = w * w * (3 - 2 * w) * forca
    f = f * (1 - w) + alvo * w
    if lua and (som in RUIDOS or som in ONDAS):   # a cena toda no tom do som: forte nos ruidos; nas frequencias, lua mais escura para a onda acender na frente
        c = np.array(TOM.get(som, TEMAS[som][2]), float); c /= c.max(); y = (f @ luz)[..., None] ** 1.12; duo = y * (c + (1 - c) * y ** 2.2 * .45)
        q, b = (.90, FORCA.get(som, 1.)) if som in RUIDOS else (.62, .62); f = np.clip((f * (1 - q) + duo * q) * b, 0, 1)
    return f

def lut(arq, som, n=33, lua=False):
    e = np.linspace(0, 1, n); b, g, r = np.meshgrid(e, e, e, indexing="ij"); v = pintar(np.stack([r, g, b], -1), som, lua).reshape(-1, 3)
    with open(arq, "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n"); np.savetxt(f, v, fmt="%.5f")
    return arq

def fundo(som, clima, pe, pasta, vel="null"):
    """Entradas e filtros da cena pronta, com chuva ou neve se for o caso. Entrega em [c]; os textos entram depois, na entrada len(entradas)."""
    s = "-pe" if pe else ""; arq = os.path.join(PASTA_3D, f"mar{s}.mp4")
    ent = [[*(["-stream_loop", "-1"] if pe else []), "-i", arq]]
    fl = f"[0:v]{vel},{RGB},lut3d=file={lut(os.path.join(pasta, 'cor.cube'), som, lua=not pe)}[c0];"
    if clima: ent.append(["-stream_loop", "-1", "-i", os.path.join(PASTA_3D, f"tempo-{clima}{s}.mp4")]); fl += f"[1:v]{RGB}[k];[c0][k]blend=all_mode=screen:shortest=1[c];"
    else: fl += "[c0]null[c];"
    return ent, fl
