"""Gera o video, envia ao canal Night Studio Sleep e agenda para as 3:00 da manha (Brasilia)."""
import datetime as dt, os, subprocess, sys, time
import catalogo as cat
CANAL = "nightstudiosleep"   # trava: nunca publica em outro canal

def paginas(rec, **kw):
    req = rec.list(maxResults=50, **kw)
    while req:
        res = req.execute(); yield from res.get("items", []); req = rec.list_next(req, res)

def por_na_playlist(yt, som, vid):
    nome = cat.playlist(som)
    pid = next((p["id"] for p in paginas(yt.playlists(), part="snippet", mine=True) if p["snippet"]["title"] == nome), None)
    if not pid:
        pid = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": nome, "defaultLanguage": "en",
            "description": cat.descricao_playlist(som)}, "status": {"privacyStatus": "public"}}).execute()["id"]
        time.sleep(15)
    yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(num_retries=5)
    print("Playlist:", nome)

HORA = 3   # estreia as 3h da manha de Brasilia
def estreia(agora):
    q = agora.replace(hour=HORA, minute=0, second=0, microsecond=0)
    return q if q >= agora + dt.timedelta(hours=1) else q + dt.timedelta(days=1)

def por_capa(yt, vid, tentativas=6):
    """O YouTube as vezes recusa a capa logo apos o envio: espera e tenta de novo."""
    from googleapiclient.http import MediaFileUpload
    for n in range(tentativas):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload("capa.jpg", mimetype="image/jpeg")).execute()
            print("Capa enviada:", vid); return
        except Exception:
            if n == tentativas - 1: raise
            time.sleep(30 * (n + 1))

def conectar():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token"))
    canais = yt.channels().list(part="snippet,contentDetails", mine=True).execute().get("items", [])
    nome = canais[0]["snippet"]["title"] if canais else "nenhum"
    if CANAL not in nome.lower().replace(" ", ""): raise SystemExit(f"A autorizacao e do canal errado ({nome}). Nada foi publicado.")
    return yt, canais[0]

def main():
    if not all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        print("Chaves do YouTube ainda nao configuradas. Nada a fazer."); return
    from googleapiclient.http import MediaFileUpload
    agora = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3)))
    quando = estreia(agora)
    horas = os.environ.get("HORAS") or "10"; dia = quando.date()
    if not os.environ.get("SOM") and os.environ.get("MODO") != "publico" and float(horas) >= 10 and not cat.dia_de_video(dia):
        print(f"Hoje nao tem envio: o canal publica a cada 48 horas ({dia:%d/%m} e dia de folga)."); return
    som = os.environ.get("SOM") or cat.som_do_dia(dia); modelo = os.environ.get("MODELO") or cat.modelo_do_dia(dia)
    yt, canal = conectar(); nome = canal["snippet"]["title"]
    try:
        import configurar; configurar.preencher(yt)
    except Exception as e: print("Canal nao preenchido:", e)
    if float(horas) == 0: print("Acesso ao canal OK:", nome); return   # so confere, nao envia nada
    subprocess.run([sys.executable, "gerar.py", "--horas", horas, "--seed", str(dia.toordinal() + 5000000 + 1000003 * list(cat.SONS).index(som)), "--som", som, "--modelo", modelo,
                    "--saida", "video.mp4", "--capa", "capa.jpg", "--frase", os.environ.get("FRASE") or cat.frase_do_dia(dia)], check=True)
    publico = os.environ.get("MODO") == "publico" and float(horas) >= 10   # lote: sai na hora
    agendar = float(horas) >= 10 and not publico; status = {"privacyStatus": "public" if publico else "private", "selfDeclaredMadeForKids": False}
    if agendar: status["publishAt"] = quando.isoformat()
    req = yt.videos().insert(part="snippet,status", body={"snippet": {"title": cat.titulo(som), "description": __import__("inscricao").com_link(cat.descricao(som)), "tags": cat.tags(som),
        "categoryId": "10", "defaultLanguage": "en"}, "status": status}, media_body=MediaFileUpload("video.mp4", mimetype="video/mp4", chunksize=16 << 20, resumable=True))
    r = None
    while r is None: _, r = req.next_chunk(num_retries=5)
    for rotulo, f in (("Capa", lambda: por_capa(yt, r["id"])),
                      ("Playlist", lambda: float(horas) >= 10 and por_na_playlist(yt, som, r["id"]))):
        try: f()
        except Exception as e: print(rotulo, "nao enviada:", e)
    print("Publicado:" if publico else "Agendado:" if agendar else "Teste privado:", cat.titulo(som), "| abertura", modelo, f"| {quando:%d/%m %H:%M}" if agendar else "|", "https://youtu.be/" + r["id"])

if __name__ == "__main__": main()
