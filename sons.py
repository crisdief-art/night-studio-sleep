"""Night Studio Sleep - sons (mesma receita aprovada)."""
import subprocess
import numpy as np

SR, W, H, FPS, INTRO = 48000, 1280, 720, 2, 90
BLOCO = SR * 10          # blocos de 10 s
FADE = SR                # emenda de 1 s

def ruido(rng, n, inclinacao, baixo, alto):
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    ganho = (f / 1000.0) ** inclinacao
    ganho *= 1 / (1 + (baixo / f) ** 4) / (1 + (f / alto) ** 4)
    x = np.fft.irfft(spec * ganho, n)
    return x / (np.std(x) + 1e-9)

def bloco(rng, perfil):
    n = BLOCO + FADE
    canais = []
    for _ in range(2):
        x = (ruido(rng, n, -0.35, 250, perfil["brilho"]) * 0.070 +   # chuva
             ruido(rng, n, -1.0, 30, 500) * perfil["grave"])         # ruido marrom
        for _ in range(rng.poisson(perfil["gotas"] * n / SR)):       # gotas
            d = int(SR * rng.uniform(0.004, 0.02)); i = rng.integers(0, n - d)
            t = np.arange(d) / SR
            x[i:i+d] += (np.sin(2*np.pi*rng.uniform(900, 3500)*t)
                         * np.exp(-t * rng.uniform(250, 600)) * rng.uniform(0.01, 0.07))
        canais.append(x)
    return np.stack(canais, axis=1)

def bloco_violeta(rng):
    """Ruido violeta: potencia sobe 6 dB por oitava."""
    n = BLOCO + FADE
    return np.stack([ruido(rng, n, 1.0, 100, 15000) * 0.045 for _ in range(2)], axis=1)

def bloco_cinza(rng):
    """Ruido cinza: inverso da curva A, soa igual em todas as alturas para o ouvido."""
    n = BLOCO + FADE
    f = np.fft.rfftfreq(n, 1 / SR); f[0] = 1
    f2 = f * f
    a = (12194**2 * f2**2) / ((f2 + 20.6**2) * np.sqrt((f2 + 107.7**2) * (f2 + 737.9**2)) * (f2 + 12194**2))
    ganho = np.clip(1 / (a / a.max()), 1, 10) / (1 + (25 / f) ** 4) / (1 + (f / 14000) ** 4)
    canais = []
    for _ in range(2):
        x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * ganho, n)
        canais.append(x / (np.std(x) + 1e-9) * 0.075)
    return np.stack(canais, axis=1)

def bloco_lareira(rng):
    """Lareira: brasa grave e abafada, com estalos de lenha."""
    n = BLOCO + FADE
    b = np.stack([ruido(rng, n, -1.0, 30, 900) * 0.060 + ruido(rng, n, -0.5, 200, 4000) * 0.006
                  for _ in range(2)], axis=1)
    for _ in range(rng.poisson(14 * n / SR)):
        d = int(rng.integers(40, 400)); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR
        forte = rng.uniform(0.03, 0.10) if rng.random() < 0.9 else rng.uniform(0.12, 0.22)
        estalo = ruido(rng, max(d, 64), 0.2, 400, 9000)[:d] * np.exp(-t * rng.uniform(80, 300)) * forte
        lado = rng.uniform(0.3, 0.7)
        b[i:i+d, 0] += estalo * (1 - lado); b[i:i+d, 1] += estalo * lado
    return b

def bloco_riacho(rng):
    """Riacho: agua correndo com bolhas pequenas."""
    n = BLOCO + FADE
    b = np.stack([ruido(rng, n, -0.4, 250, 6000) * 0.065 for _ in range(2)], axis=1)
    for _ in range(rng.poisson(35 * n / SR)):
        d = int(SR * rng.uniform(0.01, 0.04)); i = int(rng.integers(0, n - d)); t = np.arange(d) / SR
        f0 = rng.uniform(350, 1100)
        bolha = np.sin(2*np.pi*(f0*t + f0*0.5*t*t/(d/SR))) * np.exp(-t * rng.uniform(60, 150)) * rng.uniform(0.008, 0.03)
        b[i:i+d, int(rng.integers(0, 2))] += bolha
    return b

def camadas(rng, amp, incl, baixo, alto):
    return np.stack([ruido(rng, BLOCO + FADE, incl, baixo, alto) * amp for _ in range(2)], axis=1)

def trovoes(rng, b):
    """Trovao distante e suave, de vez em quando."""
    if rng.random() < 0.18:
        d = int(SR * rng.uniform(4, 7)); i = int(rng.integers(0, BLOCO - d)); t = np.arange(d) / SR
        env = (1 - np.exp(-t * 3)) * np.exp(-t * rng.uniform(0.6, 1.0)) * np.minimum(1, (d / SR - t))
        ronco = np.stack([ruido(rng, d, -1.2, 25, 220) for _ in range(2)], axis=1)
        b[i:i+d] += ronco * env[:, None] * rng.uniform(0.08, 0.16)
    return b

def moldar(out, k, som):
    """Efeitos continuos, calculados pelo tempo absoluto (sem emendas)."""
    t = k / SR
    if som == "mar":
        onda = (0.5 - 0.5 * np.cos(2*np.pi*t/9)) ** 2
        onda2 = (0.5 - 0.5 * np.cos(2*np.pi*t/14 + 1.7)) ** 2
        out *= (0.25 + 0.7 * onda + 0.35 * onda2)[:, None]
    if som == "vento":
        rajada = 0.55 + 0.25*np.sin(2*np.pi*t/17) + 0.18*np.sin(2*np.pi*t/7.3 + 2)
        out *= rajada[:, None]
    if som == "grilos":
        for freq, ritmo, fase, vol in ((4200, 1.3, 0.0, 0.060), (3700, 0.9, 0.4, 0.042), (4600, 0.7, 0.7, 0.025)):
            canto = np.clip(np.sin(2*np.pi*ritmo*t + fase*6), 0, 1) ** 4 * np.clip(np.sin(2*np.pi*24*t), 0, 1)
            out += (np.sin(2*np.pi*freq*t) * canto * vol)[:, None]
    if som == "riacho":
        out *= (0.85 + 0.10*np.sin(2*np.pi*0.7*t) + 0.07*np.sin(2*np.pi*1.9*t + 1))[:, None]
    if som == "aviao":
        out += ((0.010*np.sin(2*np.pi*115*t) + 0.006*np.sin(2*np.pi*230*t)) * (0.85 + 0.15*np.sin(2*np.pi*0.03*t)))[:, None]
    if som == "coracao":
        T = 60 / 62                                     # 62 batidas por minuto
        batida = np.zeros_like(t)
        for atraso, forca in ((0.0, 0.32), (0.28, 0.22)):  # "tum-tum"
            p = (t - atraso) % T
            batida += (np.sin(2*np.pi*52*p) + 0.5*np.sin(2*np.pi*104*p)) * np.exp(-p * 22) * forca
        out += batida[:, None]
    if som == "ventilador":
        out += (0.012*np.sin(2*np.pi*100*t) + 0.006*np.sin(2*np.pi*200*t))[:, None]
    if som in BINAURAL:
        base, dif = BINAURAL[som]
        for canal, f in ((0, base), (1, base + dif)):
            if som.endswith("_mix"):
                out[:, canal] += 0.060*np.sin(2*np.pi*f*t) + 0.018*np.sin(2*np.pi*2*f*t)
            else:
                out[:, canal] = 0.070*np.sin(2*np.pi*f*t)   # puro: sem ruido nem harmonicos
    if som in ("f528", "f174", "f285", "f396", "f639", "f741", "f777", "f888"):
        base = int(som[1:])
        tom = 0.050*np.sin(2*np.pi*base*t) + 0.035*np.sin(2*np.pi*(base/2)*t)
        out += (tom * (0.8 + 0.2*np.sin(2*np.pi*0.05*t)))[:, None]
    if som == "f432":
        pulso = 0.8 + 0.2 * np.sin(2*np.pi*0.05*t)
        tom = (0.050*np.sin(2*np.pi*432*t) + 0.040*np.sin(2*np.pi*216*t) + 0.030*np.sin(2*np.pi*108*t))
        out += (tom * pulso)[:, None]
    return out

RESERVA = {"tempestade": "trovao", "trovaolonge": "trovao", "chuvaforte": "chuva", "mata": "chuva", "chuvavento": "chuva", "nevasca": "vento", "neve": "vento"}
def gerar_audio(caminho, segundos, seed, som="chuva"):
    import natureza
    if som in natureza.CENAS:   # chuva, tempestade e neve: gravacoes reais (26/12/2026)
        try: natureza.gravar(caminho, segundos, seed, som); print("Som de gravacoes reais:", som); return
        except Exception as e: print("Gravacoes falharam, usando o som sintetizado:", e); som = RESERVA.get(som, som)
    rng = np.random.default_rng(seed)
    perfil = dict(brilho=rng.uniform(4500, 8000), grave=rng.uniform(0.04, 0.08),
                  gotas=rng.uniform(8, 30))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR),
        "-ac", "2", "-i", "-", "-c:a", "aac", "-b:a", "160k", caminho], stdin=subprocess.PIPE)
    fase = np.linspace(0, np.pi / 2, FADE)[:, None]
    cauda, feito, total, forca = None, 0, int(segundos * SR), 1.0
    while feito < total:
        if som == "violeta":
            b = bloco_violeta(rng)
        elif som == "lareira":
            b = bloco_lareira(rng)
        elif som == "riacho":
            b = bloco_riacho(rng)
        elif som == "aviao":
            b = camadas(rng, 0.11, -0.9, 30, 1500)
        elif som == "coracao":
            b = camadas(rng, 0.035, -1.2, 20, 400)
        elif som == "janela":
            b = bloco(rng, dict(brilho=6000, grave=0.035, gotas=60))
        elif som == "cinza":
            b = bloco_cinza(rng)
        elif som == "verde":
            b = camadas(rng, 0.085, -0.2, 220, 1100)   # ruido verde: centro perto de 500 Hz
        elif som == "azul":
            b = camadas(rng, 0.045, 0.5, 100, 15000)   # ruido azul: sobe 3 dB por oitava
        elif som == "marrom":
            b = camadas(rng, 0.10, -1.0, 25, 6000)
        elif som == "rosa":
            b = camadas(rng, 0.065, -0.5, 30, 14000)
        elif som == "mar":
            b = camadas(rng, 0.085, -0.75, 40, 5000)
        elif som in ("f432", "f528", "f174", "f285", "f396", "f639", "f741", "f777", "f888"):
            b = camadas(rng, 0.012, -0.5, 60, 4000)
        elif som in ("delta", "teta", "delta_mix", "teta_mix"):
            b = camadas(rng, 0.022, -0.6, 40, 6000)
        elif som == "deltamar":
            b = camadas(rng, 0.040, -0.75, 40, 4000)
        elif som == "branco":
            b = camadas(rng, 0.050, 0.0, 60, 11000)
        elif som == "ventilador":
            b = camadas(rng, 0.075, -0.8, 50, 2500)
        elif som == "vento":
            b = camadas(rng, 0.095, -0.9, 80, 1400)
        elif som == "grilos":
            b = camadas(rng, 0.030, -1.0, 30, 2000)
        elif som == "barraca":
            b = bloco(rng, dict(brilho=3500, grave=0.04, gotas=55))
        elif som == "carro":
            b = bloco(rng, dict(brilho=2200, grave=0.11, gotas=18))
        else:
            forca = float(np.clip(forca + rng.normal(0, 0.03), 0.75, 1.2))  # chuva varia devagar
            b = bloco(rng, perfil) * forca
            if som == "trovao":
                b = trovoes(rng, b)
        if cauda is not None:
            b[:FADE] = b[:FADE] * np.sin(fase) + cauda * np.cos(fase)
        cauda = b[BLOCO:].copy()
        out = b[:min(BLOCO, total - feito)].copy()
        k = np.arange(feito, feito + len(out))
        out = moldar(out, k, som)
        out *= np.clip(np.minimum(k / (SR*5), (total - k) / (SR*10)), 0, 1)[:, None]
        ff.stdin.write((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())
        feito += len(out)
    ff.stdin.close()
    if ff.wait(): raise SystemExit("Erro no ffmpeg (audio)")

BINAURAL = {   # tom base (ouvido esquerdo), diferenca em Hz no direito
    "delta": (100.0, 2.0), "teta": (150.0, 5.0), "deltamar": (90.0, 1.5),
    "delta_mix": (100.0, 2.0), "teta_mix": (150.0, 5.0),
}
