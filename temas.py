"""Nome na tela, fundo e cor de cada som."""
VIOLETA = (150, 90, 255)

TEMAS = {   # nome na tela, cor de fundo, cor do desenho
    "chuva":   ("GENTLE RAIN",   (8, 14, 28),  (95, 135, 200)),
    "trovao":  ("THUNDER STORM", (10, 9, 20),  (170, 185, 255)),
    "marrom":  ("BROWN NOISE",   (28, 15, 8),  (170, 105, 55)),
    "rosa":    ("PINK NOISE",    (30, 8, 22),  (255, 105, 170)),
    "mar":     ("OCEAN WAVES",   (4, 18, 30),  (50, 150, 180)),
    "f432":    ("432 HZ",        (6, 24, 22),  (70, 215, 180)),
    "violeta": ("VIOLET NOISE",  (14, 6, 32),  VIOLETA),
}

TEMAS.update({
    "barraca":  ("TENT RAIN",    (8, 20, 14),  (120, 190, 130)),
    "carro":    ("CAR RAIN",     (16, 14, 18), (150, 150, 190)),
    "grilos":   ("NIGHT CRICKETS", (6, 18, 10), (150, 210, 100)),
    "vento":    ("NIGHT WIND",   (14, 18, 24), (150, 175, 200)),
    "ventilador": ("FAN NOISE",  (16, 18, 20), (140, 190, 200)),
    "branco":   ("WHITE NOISE",  (20, 20, 24), (215, 215, 225)),
    "lareira":  ("COZY FIREPLACE", (26, 12, 6), (240, 140, 60)),
    "riacho":   ("FOREST STREAM", (6, 20, 22), (90, 190, 200)),
    "janela":   ("RAIN ON WINDOW", (8, 14, 28), (120, 160, 215)),
    "aviao":    ("AIRPLANE CABIN", (14, 16, 24), (160, 175, 210)),
    "coracao":  ("CALM HEARTBEAT", (26, 6, 12), (230, 90, 110)),
    "verde":    ("GREEN NOISE",  (6, 22, 12),  (90, 200, 120)),
    "cinza":    ("GREY NOISE",   (18, 18, 20), (170, 170, 180)),
    "azul":     ("BLUE NOISE",   (6, 12, 32),  (90, 140, 240)),
    "f528":     ("528 HZ",       (26, 20, 6),  (225, 190, 80)),
    "f174":     ("174 HZ",       (12, 10, 30), (140, 130, 235)),
    "f285":     ("285 HZ",       (6, 22, 30),  (90, 190, 225)),
    "f396":     ("396 HZ",       (28, 10, 12), (235, 125, 120)),
    "f639":     ("639 HZ",       (10, 24, 12), (130, 215, 140)),
    "f741":     ("741 HZ",       (8, 14, 34),  (110, 160, 240)),
    "f777":     ("777 HZ",       (24, 16, 4),  (245, 200, 90)),
    "f888":     ("888 HZ",       (22, 8, 30),  (200, 140, 235)),
})
TEMAS.update({
    "delta":    ("PURE DELTA", (8, 8, 30),  (110, 140, 255)),
    "delta_mix": ("DELTA + NOISE", (8, 8, 30),  (110, 140, 255)),
    "teta_mix": ("THETA + NOISE", (24, 8, 30), (200, 120, 240)),
    "teta":     ("PURE THETA", (24, 8, 30), (200, 120, 240)),
    "deltamar": ("DEEP DELTA",  (4, 14, 34), (80, 170, 220)),
})
TEMAS.update({   # chuva e neve com gravacoes reais
    "tempestade":  ("HEAVY STORM",     (8, 8, 22),   (125, 130, 240)),
    "chuvaforte":  ("HEAVY RAIN",      (6, 14, 30),  (70, 140, 235)),
    "mata":        ("FOREST RAIN",     (6, 20, 14),  (95, 200, 150)),
    "trovaolonge": ("DISTANT THUNDER", (14, 10, 26), (175, 140, 235)),
    "chuvavento":  ("WINDY RAIN",      (8, 18, 24),  (100, 185, 205)),
    "nevasca":     ("ARCTIC BLIZZARD", (12, 18, 28), (95, 175, 255)),
    "neve":        ("SNOW STORM",      (16, 18, 26), (135, 160, 250)),
})
