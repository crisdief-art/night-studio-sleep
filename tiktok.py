"""Versao em pe (1080x1920) para o TikTok: a lua no mar em 3D e a contagem do comeco ao fim, 59 minutos (sem tela preta).
Uso: python tiktok.py --som tempestade --seed 1 --frase "..." --saida tiktok.mp4"""
import argparse, os, shutil, subprocess, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import cairocffi as cairo
import cenas, visual as v, mar3d
from gerar import CLIMA, COR
from sons import gerar_audio
from temas import TEMAS
W, H, F, MIN = 1080, 1920, 30, 59
TX, TY, TW, TH = 240, 1366, 600, 100   # faixa da contagem

def textos(som, frase, arq):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); k = v.mix(v.cor(som), v.CREME, .25); a, b = v.nome_de(som); v.FRASE = frase
    v.marca(c, W/2, 100, 130, "m")
    c.select_font_face("Poppins", 0, 1); c.set_font_size(92); l1, l2, e = c.text_extents(a)[4], c.text_extents(b)[4], 26; t = min(1, 940 / (l1 + l2 + e)); x = (W - (l1 + l2 + e) * t) / 2
    v.texto(c, a, x, 330, 92 * t, v.CREME, True); v.texto(c, b, x + (l1 + e) * t, 330, 92 * t, k, True)
    v.frase(c, W/2, 398, 38, 900, "m", linhas=1)
    v.texto(c, "Stereo headphones, sleep timer" if som in v.BINAURAIS else "Sleep timer", W/2, 1354, 34, v.OURO, alinha="m"); s.write_to_png(arq)
    im = Image.open(arq).convert("RGBA"); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([290, 1300, 790, 1490], 90, fill=150)   # sombra atras das letras, para ler bem sobre o mar
    m = ImageChops.lighter(m.filter(ImageFilter.GaussianBlur(45)), im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda p: min(190, int(p * 1.4))))
    f = Image.new("RGBA", (W, H), (6, 8, 24, 255)); f.putalpha(m); Image.alpha_composite(f, im).save(arq)

def contagem(seg):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); c = cairo.Context(s); v.contagem(c, v.DUR - seg, TW/2, 84, 94, alinha="m"); s.flush(); r = bytes(s.get_data()); s.finish(); return r

def cena(tmp, som, frase, saida):
    """Laco sem emenda: a cena real do tema, ou a lua gigante no mar na cor do som, com a onda nas frequencias."""
    textos(som, frase, os.path.join(tmp, "texto.png")); quadros = 20 * F
    if cenas.tem_pe(som): ent, fl, quadros = cenas.fundo_pe(som, CLIMA.get(som))   # cena real do tema
    else:
        ent, fl = mar3d.fundo(som, CLIMA.get(som), True, tmp)
        if v.tem_sinal(som):   # a onda do som na frente da lua
            fl += f"[c][{len(ent)}:v]overlay=format=gbrp[o];"; ent.append(["-i", v.sinal_video(som, 20, cenas.ONDA_Y, cenas.ONDA_ALT, os.path.join(tmp, "onda.mov"))]); fl = fl + "[o]null[c2];"
    u = "c2" if "[c2]" in fl else "c"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sum(ent, []), "-i", os.path.join(tmp, "texto.png"), "-filter_complex",
        fl + f"[{u}][{len(ent)}:v]overlay=format=gbrp[v];[v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{COR}[f]",
        "-map", "[f]", "-frames:v", str(quadros), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-bf", "0", "-r", str(F), saida], check=True)

def gerar(som, seed, saida, frase=None, minutos=MIN):
    if frase is None:   # frase da noite, a mesma do YouTube
        import datetime as dt, catalogo; frase = catalogo.frase_do_dia(dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date())
    tmp = tempfile.mkdtemp(); T = minutos * 60; p = lambda n: os.path.join(tmp, n)
    try:
        gerar_audio(p("a.m4a"), T, seed, som); cena(tmp, som, frase, p("laco.mkv"))
        ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", p("laco.mkv"), "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{TW}x{TH}", "-r", "1", "-i", "-", "-i", p("a.m4a"),
            "-filter_complex", f"[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[n];[0:v][n]overlay={TX}:{TY}:alpha=premultiplied:eof_action=repeat:format=yuv420,{COR}[v]", "-map", "[v]", "-map", "2:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "3500k", "-bufsize", "7000k", "-r", str(F), "-g", str(F*4), "-c:a", "copy", "-t", str(T), "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
        for q in range(T): ff.stdin.write(contagem(MIN * 60 - q))
        ff.stdin.close()
        if ff.wait(): raise SystemExit("Erro no ffmpeg (video)")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida], capture_output=True, text=True, check=True).stdout)
        if abs(d - T) > 1: raise SystemExit(f"Duracao errada: {d}s")
        print("Pronto:", saida, d)
    finally: shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--som", choices=list(TEMAS), required=True); a.add_argument("--seed", type=int, default=1); a.add_argument("--frase"); a.add_argument("--saida", default="tiktok.mp4"); a.add_argument("--minutos", type=int, default=MIN)
    o = a.parse_args(); gerar(o.som, o.seed, o.saida, o.frase, o.minutos)
