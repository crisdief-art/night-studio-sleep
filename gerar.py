"""Night Studio Sleep - video de 10 horas: abertura de 1:30 e depois tela preta.
Uso: python gerar.py --som marrom --modelo cidade --horas 10 --seed 1 --saida video.mp4 --capa capa.jpg"""
import argparse, os, shutil, subprocess, tempfile
import numpy as np
import visual
from sons import gerar_audio
from temas import TEMAS

# Tela preta aprovada na TV: preto reforcado (Y=8), 1080p, 30 quadros/s. NAO MUDAR.
FPS_V, PRETO, FPS, INTRO = 30, 8, 10, 90
COR = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS_V), "-g", str(FPS_V * 2)]

PASTA_3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abertura")

def abertura_3d(saida, som, seg):
    """Janela em 3D (Three.js, abertura/): a persiana fecha em 1:30. O quarto e o ceu pegam a cor do som do dia."""
    forte = [c / max(TEMAS[som][2]) for c in TEMAS[som][2]]; noite = (.35, .45, 1.)
    r, g, b = [.72 * c ** 1.3 + .22 * n for c, n in zip(forte, noite)]
    vel = f"setpts=PTS*{seg / INTRO:.5f}"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(PASTA_3D, "janela-cor.mp4"), "-i", os.path.join(PASTA_3D, "janela-fixa.mp4"),
        "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-filter_complex",
        f"[0:v]{vel},scale=in_color_matrix=bt709:in_range=tv,format=gbrp,colorchannelmixer=rr={r:.3f}:gg={g:.3f}:bb={b:.3f}[a];"
        f"[1:v]{vel},scale=in_color_matrix=bt709:in_range=tv,format=gbrp[l];[a][l]blend=all_mode=screen[c];[c][2:v]overlay=alpha=premultiplied:format=gbrp[v];"
        f"[v]fps={FPS_V},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,fade=t=out:st={max(seg - 2, 0)}:d=2,{COR}[f]",
        "-map", "[f]", "-t", str(seg), *X264, saida], stdin=subprocess.PIPE)
    for q in range(seg * FPS):
        ff.stdin.write(visual.textos_janela(som, q / FPS))
    ff.stdin.close()
    if ff.wait(): raise RuntimeError("ffmpeg")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
    if abs(d - seg) > .1: raise RuntimeError(f"duracao {d}s")

def abertura(saida, som, modelo, seg):
    try: abertura_3d(saida, som, seg); print("Abertura 3D pronta")
    except Exception as e: print("Abertura 3D falhou, usando a desenhada:", e); abertura_desenho(saida, som, modelo, seg)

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
    if o.capa: capa(o.capa, o.som, o.modelo)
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
