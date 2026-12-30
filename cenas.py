"""Cena real de cada tema (30/12/2026): a capa e o 1:30 inicial mostram o que o titulo promete. Lacos em abertura/tema-<som>.mp4 (Pexels).
Ruidos, frequencias, binaurais e batimento nao tem cena propria: ficam com a lua em 3D, na cor do ruido ou com a onda do som na frente."""
import os
from PIL import Image
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abertura")
# som: (segundo do laco usado na capa, brilho da capa, autor)
CENAS = {
 "neve": (6, 1.30, "CIMA Photo & Film"), "nevasca": (6, 1.45, "Domianick Arts"), "chuvaforte": (6, 1.45, "Wayne Speedy"), "chuva": (6, 1.30, "Nelson Axigoth"),
 "janela": (6, 1.50, "Phil Desforges"), "carro": (5, 1.15, "Evgenij Mikhailov"), "barraca": (6, 1.75, "cottonbro studio"), "trovao": (17.4, 1.25, "Stefano Barbieri"),
 "tempestade": (12, 1.10, "Ricky Esquivel"), "trovaolonge": (2, 1.45, "Luz Calor Som"), "mata": (6, 1.60, "binary Ego"), "chuvavento": (6, 1.45, "Ankittt Bhattacharjee"),
 "mar": (6, 1.45, "Melike"), "riacho": (6, 1.70, "Ünal Karabiber"), "grilos": (5, 1.45, "Just For Music And Film"), "vento": (6, 1.45, "Nui Malama"),
 "lareira": (3, 1.15, "German Suarez"), "ventilador": (6, 1.35, "Sergei Starostin"), "aviao": (7, 1.45, "Kelly"),
}
CLIMA_3D = {"neve", "nevasca", "chuvaforte", "tempestade", "trovao", "chuvavento", "barraca", "mata"}   # nestas a chuva ou a neve em 3D cai por cima da cena
def arquivo(som): return f"tema-{som}.mp4"
def tem(som): return som in CENAS and os.path.exists(os.path.join(PASTA, arquivo(som)))
def credito(som): return f" Video by {CENAS[som][2]} on Pexels." if tem(som) else ""

# versoes em pe (TikTok, chamadas e Shorts): abertura/tema-<som>-pe.mp4, com outros clipes, gravados em pe
AUTORES_PE = {"neve": "iPhone Snaps", "nevasca": "Ekrem Metin", "chuvaforte": "Arto Suraj", "chuva": "gusat silviu", "janela": "Phil Desforges", "carro": "Evgenij Mikhailov",
    "barraca": "cottonbro studio", "trovao": "Matthias Groeneveld", "tempestade": "Dhruv Jangid", "trovaolonge": "Luz Calor Som", "mata": "Shilpesh Patil", "chuvavento": "Atahan Demir",
    "mar": "Nui Malama", "riacho": "Engin Akyurt", "grilos": "Nui Malama", "vento": "Nui Malama", "lareira": "Yunus KARA", "ventilador": "Phát Trương", "aviao": "Kelly"}
ONDA_Y, ONDA_ALT = 870, 150   # altura da onda, na frente da lua em pe
def arquivo_pe(som): return os.path.join(PASTA, f"tema-{som}-pe.mp4")
def tem_pe(som): return som in AUTORES_PE and os.path.exists(arquivo_pe(som))
def credito_pe(som): return f" Video by {AUTORES_PE[som]} on Pexels." if tem_pe(som) else ""
def duracao(arq):
    import subprocess
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq], capture_output=True, text=True, check=True).stdout)
def fundo_pe(som, clima):
    """Como o mar3d.fundo, com a cena do tema em pe. Entrega em [c] e diz quantos quadros o laco precisa ter para nao dar salto."""
    rgb = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"; d = duracao(arquivo_pe(som)); ent = [["-stream_loop", "-1", "-i", arquivo_pe(som)]]; fl = f"[0:v]{rgb}[a];"
    if clima and som in CLIMA_3D:
        ent.append(["-stream_loop", "-1", "-i", os.path.join(PASTA, f"tempo-{clima}-pe.mp4")]); fl += f"[1:v]{rgb}[k];[a][k]blend=all_mode=screen[c];"; d = 20
    else: fl += "[a]null[c];"
    return ent, fl, round(d * 30)

def sombra(arq, forca=165):
    """Escurece o lado esquerdo, onde ficam os textos."""
    g = Image.new("L", (1920, 1)); g.putdata([int(forca * min(1, max(0, 1.25 - x / 1000))) for x in range(1920)])
    s = Image.new("RGBA", (1920, 1080), (4, 6, 16, 255)); s.putalpha(g.resize((1920, 1080))); s.save(arq); return arq

def fundo(som, clima, tmp, seg, fps):
    """Entradas e filtros da cena, que escurece aos poucos com a contagem. Entrega em [c]; os textos entram depois, na entrada len(entradas)."""
    rgb = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"
    ent = [["-stream_loop", "-1", "-i", os.path.join(PASTA, arquivo(som))], ["-loop", "1", "-framerate", str(fps), "-i", sombra(os.path.join(tmp, "sombra.png"))]]
    g = 1 + (CENAS[som][1] - 1) * .6; fl = f"[0:v]fps={fps},{rgb},colorchannelmixer=rr={g:.2f}:gg={g:.2f}:bb={g:.2f}[a];"; u = "a"
    if clima and som in CLIMA_3D:
        ent.append(["-stream_loop", "-1", "-i", os.path.join(PASTA, f"tempo-{clima}.mp4")]); fl += f"[2:v]fps={fps},{rgb}[k];[a][k]blend=all_mode=screen[b];"; u = "b"
    return ent, fl + f"[{u}]fade=t=out:st={seg * .25:.2f}:d={seg * .8:.2f}[d];[d][1:v]overlay=format=gbrp:shortest=0[c];"
