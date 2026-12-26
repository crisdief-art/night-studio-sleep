"""Versao em pe (1080x1920) para o TikTok: a janela em 3D e a contagem do comeco ao fim, 59 minutos (sem tela preta).
Uso: python tiktok.py --som tempestade --seed 1 --frase "..." --saida tiktok.mp4"""
import argparse, os, shutil, subprocess, tempfile
import cairocffi as cairo
import visual as v
from gerar import CLIMA, COR, PASTA_3D
from sons import gerar_audio
from temas import TEMAS
W, H, F, MIN = 1080, 1920, 30, 59
CX, CY = 270, 470   # onde fica a janela
TX, TY, TW, TH = 240, 1362, 600, 100   # faixa da contagem

def textos(som, frase, arq):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); k = v.mix(v.cor(som), v.CREME, .25); a, b = v.nome_de(som); v.FRASE = frase
    v.marca(c, W/2, 100, 130, "m")
    c.select_font_face("Poppins", 0, 1); c.set_font_size(92); l1, l2, e = c.text_extents(a)[4], c.text_extents(b)[4], 26; t = min(1, 940 / (l1 + l2 + e)); x = (W - (l1 + l2 + e) * t) / 2
    v.texto(c, a, x, 330, 92 * t, v.CREME, True); v.texto(c, b, x + (l1 + e) * t, 330, 92 * t, k, True)
    v.frase(c, W/2, 398, 38, 900, "m", linhas=1)
    v.texto(c, "Stereo headphones, sleep timer" if som in v.BINAURAIS else "Sleep timer", W/2, 1361, 38, v.OURO, alinha="m"); s.write_to_png(arq)

def contagem(seg):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); c = cairo.Context(s); v.contagem(c, v.DUR - seg, TW/2, 90, 108, alinha="m"); s.flush(); r = bytes(s.get_data()); s.finish(); return r

def cena(tmp, som, frase, saida):
    """Laco de 10 s: quarto na cor do som e, nos sons de chuva e neve, o tempo do lado de fora, atras da persiana."""
    forte = [c / max(TEMAS[som][2]) for c in TEMAS[som][2]]; r, g, b = [.72 * c ** 1.3 + .22 * n for c, n in zip(forte, (.35, .45, 1.))]
    arq = lambda n: ["-i", os.path.join(PASTA_3D, n)]; rgb = "scale=in_color_matrix=bt709:in_range=tv,format=gbrp"; textos(som, frase, os.path.join(tmp, "texto.png")); extra, tempo = [], "[c0]null[c];"
    if som in CLIMA:
        kr, kg, kb = [1.7 * (.6 + .4 * x) for x in forte]; extra = arq("janela-mascara-pe.mp4") + arq(f"clima-{CLIMA[som]}-pe.mp4")
        tempo = f"[c0]split[c1][c2];[c2]crop=540:830:{CX}:{CY}[lc];[3:v]{rgb}[m];[4:v]{rgb},colorchannelmixer=rr={kr:.3f}:gg={kg:.3f}:bb={kb:.3f}[k];[lc][k][m]maskedmerge[jn];[c1][jn]overlay={CX}:{CY}:format=gbrp[c];"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *arq("janela-cor-pe.mp4"), *arq("janela-fixa-pe.mp4"), "-i", os.path.join(tmp, "texto.png"), *extra, "-filter_complex",
        f"[0:v]{rgb},colorchannelmixer=rr={r:.3f}:gg={g:.3f}:bb={b:.3f}[a];[1:v]{rgb}[l];[a][l]blend=all_mode=screen[c0];{tempo}[c][2:v]overlay=format=gbrp[v];[v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{COR}[f]",
        "-map", "[f]", "-frames:v", str(10*F), "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-bf", "0", "-r", str(F), saida], check=True)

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
