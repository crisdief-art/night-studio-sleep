"""O que muda de um canal para outro na versao do TikTok."""
import catalogo as cat, cenas
from catalogo import som_do_dia, dia_de_video
from temas import TEMAS
CONTA, HORA, IA, FIXO = "night.studio.sleep", 3, False, 700000
def legenda(som):
    from sons import BINAURAL
    fone = "\n\nStereo headphones required." if som in BINAURAL and "headphones" not in cat.SONS[som][2] else ""
    return f"{TEMAS[som][0]} | 59 minute sleep timer\n\n{cat.SONS[som][2]}{fone}\n\nThe world is awake. You can rest now.\n\n10 hours with black screen on YouTube: Night Studio Sleep\n\n#sleepsounds #sleeptimer #deepsleep #nightshift #relax\n\n{cat.origem(som)}{cenas.credito_pe(som)}"
