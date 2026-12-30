"""Night Studio Sleep - video de 10 horas: abertura de 1:30 e depois tela preta.
Uso: python gerar.py --som marrom --modelo cidade --horas 10 --seed 1 --saida video.mp4 --capa capa.jpg"""
import argparse, os, shutil, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import cenas, visual, mar3d
from sons import gerar_audio
from temas import TEMAS

# Tela preta aprovada na TV: preto reforcado (Y=8), 1080p, 30 quadros/s. NAO MUDAR.
FPS_V, PRETO, FPS, INTRO = 30, 8, 10, 90
COR = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS_V), "-g", str(FPS_V * 2)]

PASTA_3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abertura")
AQUI = os.path.dirname(PASTA_3D)
POPPINS = os.path.join(AQUI, "fontes", "Poppins-Bold.ttf")

# Tempo do lado de fora da janela (26/12/2026): chuva e neve em 3D (abertura/clima.html), so nas frestas da persiana (ceu-mascara.mp4)
CLIMA = {"chuva": "chuva", "mata": "chuva", "barraca": "chuva", "carro": "chuva", "janela": "chuva", "chuvaforte": "chuvavento", "chuvavento": "chuvavento",
         "trovao": "trovao", "trovaolonge": "trovao", "tempestade": "tempestade", "nevasca": "nevasca", "neve": "neve"}
CX, CY, CW, CH = 1096, 40, 440, 660   # pedaco do quadro onde fica a janela

def _quadro3d(arq, t, w=1920, h=1080):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", os.path.join(PASTA_3D, arq), "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709:in_range=tv",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(h, w, 3) / 255.0

def _letreiro(im, xy, s, tam, cor, larg, anc="lm", brilho=None):
    """Letra enorme com sombra; diminui se nao couber."""
    f = ImageFont.truetype(POPPINS, tam)
    while f.getlength(s) > larg: tam -= 4; f = ImageFont.truetype(POPPINS, tam)
    for k, desf, extra in ((( 0, 0, 0, 235), 16, 10), ((*brilho, 150), 26, 0)) if brilho else (((0, 0, 0, 235), 16, 10),):
        c = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(c).text(xy, s, font=f, fill=k, anchor=anc, stroke_width=extra, stroke_fill=k)
        im.alpha_composite(c.filter(ImageFilter.GaussianBlur(desf)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=cor, anchor=anc)

def _selo(im, x, y, s, tam, fundo, cor, meio=False):
    f = ImageFont.truetype(POPPINS, tam); w = f.getlength(s) + 60; x -= w / 2 if meio else 0; d = ImageDraw.Draw(im)
    d.rounded_rectangle([x, y, x + w, y + tam * 1.5], radius=18, fill=fundo); d.text((x + w / 2, y + tam * .75), s, font=f, fill=cor, anchor="mm")

def capa_janela(saida, som):
    """Miniatura chamativa (aprovada em 25/12/2026): letras enormes ao lado da janela em 3D, na cor do som."""
    nome, _, cor = TEMAS[som]; k = np.array(cor) / max(cor)
    q1, q2 = _quadro3d("janela-cor.mp4", 9) * k * 1.9, _quadro3d("janela-fixa.mp4", 9) * 1.3
    f = 1 - (1 - np.clip(q1, 0, 1)) * (1 - np.clip(q2, 0, 1))
    if som in CLIMA:   # chuva ou neve bem visivel na capa
        m = _quadro3d("ceu-mascara.mp4", 9, CW, CH); c = _quadro3d(f"clima-{CLIMA[som]}.mp4", 4.2, CW, CH); j = np.s_[CY:CY + CH, CX:CX + CW]
        f[j] = f[j] * (1 - m) + np.clip(c * 2.6 * (.55 + .45 * k), 0, 1) * m
    im = Image.fromarray((f * 255).astype(np.uint8)).crop((430, 0, 1720, 726)).resize((1920, 1080), Image.BICUBIC).convert("RGBA")
    g = Image.new("L", (1920, 1)); g.putdata([int(150 * max(0, 1 - x / 1000)) for x in range(1920)])
    s = Image.new("RGBA", im.size, (4, 6, 16, 255)); s.putalpha(g.resize(im.size)); im.alpha_composite(s)
    a, b = nome.split(" ", 1); c = tuple(int(255 - (255 - 255 * x / max(cor)) * .72) for x in cor)
    _letreiro(im, (60, 330), a, 300, (255, 255, 255), 900); _letreiro(im, (60, 600), b.replace("HZ", "Hz"), 300, c, 900, brilho=c)
    _selo(im, 60, 800, "10 HOURS", 120, (237, 181, 94), (12, 14, 34)); _letreiro(im, (66, 1022), "BLACK SCREEN", 72, (255, 255, 255), 800)
    im.alpha_composite(Image.open(os.path.join(AQUI, "marca.png")).convert("RGBA").resize((357, 150), Image.LANCZOS), (50, 30))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(saida, quality=92)

def abertura_janela(saida, som, seg):
    """Janela em 3D (Three.js, abertura/): a persiana fecha em 1:30. O quarto e o ceu pegam a cor do som do dia."""
    forte = [c / max(TEMAS[som][2]) for c in TEMAS[som][2]]; noite = (.35, .45, 1.)
    r, g, b = [.72 * c ** 1.3 + .22 * n for c, n in zip(forte, noite)]
    vel = f"setpts=PTS*{seg / INTRO:.5f}"
    rgb = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"; extra, tempo = [], "[c0]null[c];"
    if som in CLIMA:   # as nuvens cobrem a lua e a chuva (ou neve) cai do lado de fora, atras da persiana
        extra = ["-i", os.path.join(PASTA_3D, "ceu-mascara.mp4"), "-stream_loop", "-1", "-i", os.path.join(PASTA_3D, f"clima-{CLIMA[som]}.mp4")]
        kr, kg, kb = [1.7 * (.6 + .4 * x) for x in forte]
        tempo = (f"[c0]split[c1][c2];[c2]crop={CW}:{CH}:{CX}:{CY}[lc];[3:v]{vel},fps={FPS_V},{rgb}[m];[4:v]{rgb},colorchannelmixer=rr={kr:.3f}:gg={kg:.3f}:bb={kb:.3f}[k];"
                 f"[lc][k][m]maskedmerge[jn];[c1][jn]overlay={CX}:{CY}:format=gbrp:shortest=1[c];")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(PASTA_3D, "janela-cor.mp4"), "-i", os.path.join(PASTA_3D, "janela-fixa.mp4"),
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1920x1080", "-r", str(FPS), "-i", "-", *extra, "-filter_complex",
        f"[0:v]{vel},fps={FPS_V},scale=in_color_matrix=bt709:in_range=tv,format=gbrp,colorchannelmixer=rr={r:.3f}:gg={g:.3f}:bb={b:.3f}[a];"
        f"[1:v]{vel},fps={FPS_V},{rgb}[l];[a][l]blend=all_mode=screen[c0];" + tempo + "[c][2:v]overlay=alpha=premultiplied:format=gbrp[v];"
        f"[v]fps={FPS_V},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,fade=t=out:st={max(seg - 2, 0)}:d=2,{COR}[f]",
        "-map", "[f]", "-t", str(seg), *X264, saida], stdin=subprocess.PIPE)
    for q in range(seg * FPS):
        ff.stdin.write(visual.textos_janela(som, q / FPS))
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("ffmpeg")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
    if abs(d - seg) > .1: raise RuntimeError(f"duracao {d}s")

def _tela(f, som): return 1 - (1 - f) * (1 - np.clip(_quadro3d(f"tempo-{CLIMA[som]}.mp4", 4.2) * 2.4, 0, 1))
def capa_3d(saida, som):
    """Miniatura do tema (30/12/2026): a cena real do som, ou a lua em 3D na cor do ruido / com a onda da frequencia, e letras enormes."""
    nome, _, cor = TEMAS[som]
    if cenas.tem(som):
        t, luz, _ = cenas.CENAS[som]; foto = os.path.join(PASTA_3D, f"capa-{som}.jpg")   # trovao: quadro do relampago mais forte
        f = np.array(Image.open(foto).convert("RGB")) / 255. if os.path.exists(foto) else np.clip(_quadro3d(cenas.arquivo(som), t) * luz, 0, 1)
        if som in cenas.CLIMA_3D: f = _tela(f, som)
        im = Image.fromarray((f * 255).astype(np.uint8)).convert("RGBA")
    else:
        f = np.clip(mar3d.pintar(_quadro3d("mar.mp4", 7.5), som, True) * 1.22, 0, 1)
        if som in CLIMA: f = _tela(f, som)   # chuva ou neve bem visivel
        im = Image.fromarray((f * 255).astype(np.uint8)).crop((330, 0, 1920, 894)).resize((1920, 1080), Image.BICUBIC).convert("RGBA")
        if visual.tem_sinal(som):
            p = os.path.join(tempfile.mkdtemp(), "s.png"); im.alpha_composite(Image.open(visual.sinal_png(som, 1.2, 860, 1920, 540, 190, p)).convert("RGBA"))
    g = Image.new("L", (1920, 1)); g.putdata([int(150 * max(0, 1 - x / 1000)) for x in range(1920)])
    s = Image.new("RGBA", im.size, (4, 6, 16, 255)); s.putalpha(g.resize(im.size)); im.alpha_composite(s)
    a, b = nome.split(" ", 1); c = tuple(int(255 - (255 - 255 * x / max(cor)) * .72) for x in cor)
    _letreiro(im, (60, 330), a, 300, (255, 255, 255), 900); _letreiro(im, (60, 600), b.replace("HZ", "Hz"), 300, c, 900, brilho=c)
    _selo(im, 60, 800, "10 HOURS", 120, (237, 181, 94), (12, 14, 34)); _letreiro(im, (66, 1022), "BLACK SCREEN", 72, (255, 255, 255), 800)
    im.alpha_composite(Image.open(os.path.join(AQUI, "marca.png")).convert("RGBA").resize((357, 150), Image.LANCZOS), (50, 30))
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(saida, quality=92)

def abertura_3d(saida, som, seg):
    """O 1:30 inicial no clima do titulo: a cena do tema escurece junto com a contagem ate a tela ficar preta. Sem cena propria, a lua se poe no mar."""
    tmp = os.path.dirname(os.path.abspath(saida)); onda = not cenas.tem(som) and visual.tem_sinal(som); q = FPS_V if onda else FPS
    if cenas.tem(som): ent, fl = cenas.fundo(som, CLIMA.get(som), tmp, seg, FPS_V)
    else: ent, fl = mar3d.fundo(som, CLIMA.get(som), False, tmp, f"setpts=PTS*{seg / INTRO:.5f},fps={FPS_V}")
    n = len(ent)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *sum(ent, []), "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1920x1080", "-r", str(q), "-i", "-", "-filter_complex",
        fl + f"[c][{n}:v]overlay=alpha=premultiplied:format=gbrp[v];[v]fps={FPS_V},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,fade=t=out:st={max(seg - 3, 0)}:d=3,{COR}[f]",
        "-map", "[f]", "-t", str(seg), *X264, saida], stdin=subprocess.PIPE)
    for i in range(seg * q): ff.stdin.write(visual.textos_janela(som, i / q, onda))
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("ffmpeg")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
    if abs(d - seg) > .1: raise RuntimeError(f"duracao {d}s")

def abertura(saida, som, modelo, seg):
    try: abertura_3d(saida, som, seg); print("Abertura 3D pronta")
    except Exception as e:
        print("Abertura da lua falhou, usando a janela:", e)
        try: abertura_janela(saida, som, seg)
        except Exception as e: print("Janela falhou, usando a desenhada:", e); abertura_desenho(saida, som, modelo, seg)

def abertura_desenho(saida, som, modelo, seg):
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-vf",
        f"fps={FPS_V},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,fade=t=out:st={max(seg - 2, 0)}:d=2," + COR, *X264, saida], stdin=subprocess.PIPE)
    for q in range(seg * FPS):
        ff.stdin.write(visual.pixels(modelo, som, q / FPS))
    ff.stdin.close()
    if ff.wait(): raise SystemExit("Erro no ffmpeg (abertura)")

def conferir_preto(arquivo, inicio):
    """Trava: para tudo se a tela preta nao for a aprovada na TV."""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(inicio), "-i", arquivo, "-map", "0:v", "-frames:v", "90",
        "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], capture_output=True, check=True).stdout
    q = np.frombuffer(b, np.uint8).reshape(-1, 1920 * 1080 * 3 // 2); y, cor = q[:, :1920 * 1080], q[:, 1920 * 1080:]
    if len(q) < 30 or y.max() > PRETO + 2 or cor.min() < 126 or cor.max() > 130 or (q != q[0]).any():
        raise SystemExit(f"Tela preta fora do padrao em {inicio}s. Nada sera publicado.")
    print("Tela preta conferida em", inicio, "s: Y", y.max())

def gerar_video(tmp, seg, som, modelo):
    intro = min(INTRO, seg); partes = [os.path.join(tmp, "intro.mp4")]; abertura(partes[0], som, modelo, intro)
    bruto = os.path.join(tmp, "preto.yuv")
    with open(bruto, "wb") as f: f.write(bytes([PRETO]) * (1920 * 1080) + bytes([128]) * (1920 * 1080 // 2))
    resto = seg - intro
    for nome, dur, vezes in (("preto", 600, resto // 600), ("fim", resto % 600, 1)):
        if dur and vezes:
            arq = os.path.join(tmp, nome + ".mp4")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-video_size", "1920x1080",
                "-framerate", str(FPS_V), "-t", str(dur), "-i", bruto, "-vf", COR, *X264, arq], check=True)
            partes += [arq] * vezes
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w") as f: f.writelines(f"file '{os.path.basename(p)}'\n" for p in partes)
    return lista

def capa(saida, som, modelo):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", "1920x1080", "-i", "-", "-vf", "scale=1280:720:flags=lanczos",
        "-frames:v", "1", "-q:v", "2", "-update", "1", saida], input=visual.pixels(modelo, som, 8, capa=True), check=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--horas", type=float, default=10); a.add_argument("--seed", type=int, default=1)
    a.add_argument("--som", choices=list(TEMAS), default="chuva"); a.add_argument("--modelo", choices=visual.MODELOS, default="persiana")
    a.add_argument("--saida", default="video.mp4"); a.add_argument("--capa"); a.add_argument("--frase", default="The world is awake. You can rest now.")
    o = a.parse_args(); visual.FRASE = o.frase; seg = int(o.horas * 3600)
    if o.capa:
        try: capa_3d(o.capa, o.som); print("Capa 3D pronta")
        except Exception as e: print("Capa 3D falhou, usando a desenhada:", e); capa(o.capa, o.som, o.modelo)
    tmp = tempfile.mkdtemp()
    try:
        audio = os.path.join(tmp, "audio.m4a"); gerar_audio(audio, seg, o.seed, o.som)
        lista = gerar_video(tmp, seg, o.som, o.modelo)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", audio, "-c", "copy", "-t", str(seg),
            "-movflags", "+faststart", o.saida], check=True)
        if seg > INTRO + 10:
            for t in (INTRO, seg // 2, seg - 6): conferir_preto(o.saida, max(t, INTRO))
        print("Pronto:", o.saida)
    finally: shutil.rmtree(tmp, ignore_errors=True)
