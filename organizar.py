"""Deixa uma playlist por som: converte as agrupadas e coloca cada video de 10 horas na sua. Nao apaga videos nem playlists."""
import os, re, sys, time
import catalogo as cat
from publicar import conectar, paginas, por_capa, por_na_playlist
yt, canal = conectar()
if os.environ.get("CAPA"):   # id do video, som e abertura: refaz so a capa
    import gerar
    for item in os.environ["CAPA"].split(";"):   # varias de uma vez: separar com ponto e virgula
        vid, som = item.split()[:2]; gerar.capa_3d("capa.jpg", som); por_capa(yt, vid)
    sys.exit()
envios = canal["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in paginas(yt.playlistItems(), part="contentDetails", playlistId=envios)]
som_de = {}
for n in range(0, len(ids), 50):
    for v in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[n:n + 50])).execute()["items"]:
        som = next((s for s in cat.SONS if cat.titulo(s) == v["snippet"]["title"]), None)
        if som and not re.match(r"PT\d+(M|S)", v["contentDetails"].get("duration", "")): som_de[v["id"]] = som   # ignora testes curtos
listas = {p["snippet"]["title"]: p["id"] for p in paginas(yt.playlists(), part="snippet", mine=True)}
for antiga in cat.ANTIGAS:   # reaproveita a playlist agrupada para o primeiro som dela
    if antiga not in listas: continue
    itens = [(i["id"], som_de.get(i["contentDetails"]["videoId"])) for i in paginas(yt.playlistItems(), part="contentDetails", playlistId=listas[antiga])]
    dono = next((s for _, s in itens if s and cat.playlist(s) not in listas), None)
    if not dono: print("Sem uso, pode ficar:", antiga); continue
    for item, s in itens:
        if s and cat.playlist(s) != cat.playlist(dono): yt.playlistItems().delete(id=item).execute()
    yt.playlists().update(part="snippet", body={"id": listas[antiga], "snippet": {"title": cat.playlist(dono),
        "description": cat.descricao_playlist(dono), "defaultLanguage": "en"}}).execute()
    listas[cat.playlist(dono)] = listas.pop(antiga); print("Convertida:", antiga, "->", cat.playlist(dono))
for nome in {cat.playlist(s) for s in cat.SONS} & set(listas):   # tira o que esta na playlist de outro som
    for i in list(paginas(yt.playlistItems(), part="contentDetails", playlistId=listas[nome])):
        s = som_de.get(i["contentDetails"]["videoId"])
        if s and cat.playlist(s) != nome: yt.playlistItems().delete(id=i["id"]).execute(); print("Movido de", nome, "para", cat.playlist(s))
time.sleep(20)
for vid, som in som_de.items():
    pl = listas.get(cat.playlist(som))
    if pl and any(i["contentDetails"]["videoId"] == vid for i in paginas(yt.playlistItems(), part="contentDetails", playlistId=pl)): continue
    por_na_playlist(yt, som, vid)
    if not pl: time.sleep(10); listas = {p["snippet"]["title"]: p["id"] for p in paginas(yt.playlists(), part="snippet", mine=True)}
print("Organizado:", {v: cat.playlist(s) for v, s in som_de.items()})
for nome in sorted({cat.playlist(s) for s in som_de.values()}):
    pid = next(p["id"] for p in paginas(yt.playlists(), part="snippet", mine=True) if p["snippet"]["title"] == nome)
    print("CONFERIDO", nome, "=", [cat.SONS[som_de[i["contentDetails"]["videoId"]]][0] for i in paginas(yt.playlistItems(), part="contentDetails", playlistId=pid) if i["contentDetails"]["videoId"] in som_de], "https://www.youtube.com/playlist?list=" + pid)
