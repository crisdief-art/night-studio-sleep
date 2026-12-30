"""Chamada curta em pe (17 s) para o TikTok: lua gigante no mar e lanternas, em 3D. Dois finais: tiktok (video longo do perfil) ou youtube (canal).
Uso: python chamada.py --som mar --seed 1 --final tiktok --saida chamada.mp4 [--frase "..."]"""
import argparse, os, shutil, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter
import cairocffi as cairo
import cenas, mar3d, visual as v
from gerar import CLIMA, COR, PASTA_3D
from sons import gerar_audio
from temas import TEMAS
W, H, F, T, SR = 1080, 1920, 30, 17, 48000
FINAIS = {"tiktok": [("Stay for the full hour", 74, v.CREME, True), ("on this profile", 56, v.OURO, False)],
          "youtube": [("10 hours, black screen", 74, v.CREME, True), ("Night Studio Sleep on YouTube", 50, v.OURO, False)],
          "shorts": [("Full 10 hours, black screen", 70, v.CREME, True), ("on this channel", 56, v.OURO, False)]}

def texto(linhas, y, arq, logo=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    if logo: v.marca(c, W/2, 130, 170, "m")
    for t, tam, k, forte in linhas: y += tam; v.texto(c, t, W/2, y, tam, k, forte, "m", 900); y += tam * .38
    s.write_to_png(arq); im = Image.open(arq).convert("RGBA")
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(16)).point(lambda p: min(210, int(p * 1.5))); som = Image.new("RGBA", (W, H), (6, 8, 24, 255)); som.putalpha(a)
    Image.alpha_composite(som, im).save(arq)

def trecho(arq):
    """Em 4 minutos do som, acha o momento mais cheio e faz ele cair perto dos 2 s."""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True, check=True).stdout, np.float32)
    n = np.sqrt((x[:len(x)//800*800].reshape(-1, 800) ** 2).mean(1)); n = np.convolve(n, np.ones(10) / 10, "same"); k = 30 + int(np.argmax(n[30:-(T * 10)]))
    print(f"pico em {k/10:.1f}s, pico/fundo {n[k]/np.median(n):.2f}"); return max(0, k / 10 - 2.0)

def gerar(som, seed, final, saida, frase=None):
    if frase is None:
        import datetime as dt, catalogo; frase = catalogo.frase_do_dia(dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date())
    i = frase.find(". ") + 1 or frase.find(", ") + 1; a, b = (frase[:i], frase[i+1:]) if i else (frase, "")
    tmp = tempfile.mkdtemp(); p = lambda n: os.path.join(tmp, n)
    try:
        gerar_audio(p("a.m4a"), 240, seed, som); ini = trecho(p("a.m4a"))
        texto([("Still awake?", 122, v.CREME, True)], 200, p("0.png")); texto([("Headphones on. Stay a moment." if som in v.BINAURAIS else "Stay here a moment.", 60, v.OURO, False)], 370, p("1.png"))
        texto([(a, 84, v.CREME, True)], 210, p("2.png")); texto([(b or " ", 60, v.OURO, False)], 335, p("3.png")); texto(FINAIS[final], 325, p("4.png"), True)
        quando = [(0, 4.0), (1.3, 4.0), (4.5, 10.8), (6.3, 10.8), (11.3, T + 1)]
        rgb = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"; real = cenas.tem_pe(som); onda = not real and v.tem_sinal(som); clima = som in CLIMA and (not real or som in cenas.CLIMA_3D)
        fl = [f"[0:v]{rgb}" + ("" if real else f",lut3d=file={mar3d.lut(p('cor.cube'), som, lua=True)}") + "[v0]"]; u = "v0"
        if onda: fl.append("[v0][7:v]overlay=format=gbrp[vo]"); u = "vo"   # a onda do som na frente da lua
        if clima: fl.append(f"[7:v]{rgb}[k];[v0][k]blend=all_mode=screen[vc]"); u = "vc"   # chuva ou neve na frente da lua
        for k, (x, z) in enumerate(quando):
            ent = f"fade=in:st={x}:d=0.6:alpha=1," if k else ""
            fl.append(f"[{k+1}:v]format=rgba,{ent}fade=out:st={z}:d=0.4:alpha=1[t{k}];[{u}][t{k}]overlay=format=gbrp[w{k}]"); u = f"w{k}"
        fl += [f"[{u}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{COR}[f]", f"[6:a]afade=in:d=0.3,loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR},afade=out:st={T-1.2}:d=1.2[s]"]
        ent = ["-stream_loop", "-1", "-t", str(T), "-i", cenas.arquivo_pe(som)] if real else ["-i", os.path.join(PASTA_3D, "lua-pe.mp4")]
        for k in range(5): ent += ["-loop", "1", "-framerate", str(F), "-t", str(T), "-i", p(f"{k}.png")]
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-ss", f"{ini:.2f}", "-t", str(T), "-i", p("a.m4a"), *(["-stream_loop", "-1", "-t", str(T), "-i", os.path.join(PASTA_3D, f"tempo-{CLIMA[som]}-pe.mp4")] if clima else ["-i", v.sinal_video(som, T, cenas.ONDA_Y, cenas.ONDA_ALT, p("onda.mov"))] if onda else []), "-filter_complex", ";".join(fl), "-map", "[f]", "-map", "[s]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-r", str(F), "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", saida], check=True)
        print("Pronto:", saida)
    finally: shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(TEMAS), required=True); a.add_argument("--seed", type=int, default=1); a.add_argument("--final", choices=list(FINAIS), required=True); a.add_argument("--saida", default="chamada.mp4"); a.add_argument("--frase")
    o = a.parse_args(); gerar(o.som, o.seed, o.final, o.saida, o.frase)
