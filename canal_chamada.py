"""O que muda de um canal para outro nas chamadas curtas do TikTok."""
import catalogo as cat, cenas
from catalogo import som_do_dia, dia_de_video
from temas import TEMAS
HORAS, FIXO = {"youtube": 22, "tiktok": 22}, 910000
CONVITE = {"youtube": "10 hours with black screen on YouTube: Night Studio Sleep", "tiktok": "The full hour is on this profile, with a sleep timer on screen."}
def legenda(som, final):
    from sons import BINAURAL
    fone = "\n\nStereo headphones required." if som in BINAURAL and "headphones" not in cat.SONS[som][2] else ""
    return f"Still awake? Stay here a moment. {TEMAS[som][0]}\n\n{cat.SONS[som][2]}{fone}\n\n{CONVITE[final]}\n\n#cantsleep #sleepsounds #deepsleep #nightshift #moon\n\n{cat.origem(som)}{cenas.credito_pe(som)}"
