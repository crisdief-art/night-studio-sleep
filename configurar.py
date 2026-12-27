"""Preenche o canal sozinho: descricao, palavras-chave, idioma e banner. Roda antes de cada envio, mas so muda o que faltar.
(A foto de perfil o YouTube nao deixa trocar por robo.)"""
from googleapiclient.http import MediaFileUpload
BIO = """Sleep sounds for a dark, quiet room.

Every video fades to a BLACK SCREEN after 1:30 and plays for 10 hours: rain, thunder, noise colors, ocean waves, Hz tones and binaural sync.

Made for light sleepers, night shift workers and anyone who needs real rest.

New sleep sounds every other day.

The world is awake. You can rest now.

Relaxation audio, not a medical treatment."""
CHAVES = '"sleep sounds" "black screen" "10 hours" "brown noise" "rain sounds" "432 hz" "binaural beats" "night studio sleep"'

def preencher(yt):
    canal = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]
    b = canal["brandingSettings"]; c = b.setdefault("channel", {}); mudou = False
    if not c.get("description"): c["description"] = BIO; mudou = True
    if not c.get("keywords"): c["keywords"] = CHAVES; mudou = True
    if not (b.get("image") or {}).get("bannerExternalUrl"):
        url = yt.channelBanners().insert(media_body=MediaFileUpload("banner.png", mimetype="image/png")).execute()["url"]
        b["image"] = {"bannerExternalUrl": url}; mudou = True
    if mudou:
        yt.channels().update(part="brandingSettings", body={"id": canal["id"], "brandingSettings": b}).execute()
    print("Canal preenchido." if mudou else "Canal ja estava preenchido.")

def trocar_banner(yt):
    """Reenvia o banner.png e substitui o atual, com o corte dele."""
    canal = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]
    b = canal["brandingSettings"]; print("Banner antigo:", (b.get("image") or {}).get("bannerExternalUrl"))
    url = yt.channelBanners().insert(media_body=MediaFileUpload("banner.png", mimetype="image/png")).execute()["url"]
    b["image"] = {"bannerExternalUrl": url}
    yt.channels().update(part="brandingSettings", body={"id": canal["id"], "brandingSettings": b}).execute()
    novo = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]["brandingSettings"]
    print("Banner novo:", (novo.get("image") or {}).get("bannerExternalUrl"))

if __name__ == "__main__":
    from publicar import conectar
    trocar_banner(conectar()[0])
