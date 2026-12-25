"""Titulos, textos, tags, playlists e a escala diaria do Night Studio Sleep (tudo em ingles, sem datas)."""
import datetime as dt
from visual import MODELOS
# som: (nome no titulo, complemento, texto, playlist)
R, N, W, H, B, A = "Rain & Storm Nights", "Noise Colors for Sleep", "Water & Nature Nights", "Hz Tones for Sleep", "Binaural Sync Nights", "Cozy Rooms & Steady Hums"
SONS = {
 "chuva": ("Soft Rain", "Quiet Rainfall for Deep Rest", "Even, unhurried rainfall with no sudden changes, so nothing pulls you back awake.", R),
 "trovao": ("Rain and Thunder", "Slow Distant Storm for Deep Rest", "Constant rain with low thunder far away on the horizon.", R),
 "janela": ("Rain on Window", "Close Raindrops for Deep Rest", "Drops tapping the glass while the room stays warm and still.", R),
 "barraca": ("Rain on a Tent", "Soft Canvas Rain for Deep Rest", "Raindrops landing on canvas just above your head.", R),
 "carro": ("Rain in a Car", "Muffled Rain for Deep Rest", "The dull, padded sound of rain on a parked car.", R),
 "marrom": ("Brown Noise", "Deep Low Rumble to Block the World", "A low, heavy rumble that covers traffic, voices and daytime noise.", N),
 "rosa": ("Pink Noise", "Smooth Balanced Sound for Rest", "Gentler than white noise, with a softer top end.", N),
 "branco": ("White Noise", "Steady Sound Wall for Rest", "One constant layer of sound to cover the noise around you.", N),
 "verde": ("Green Noise", "Mellow Midrange Sound for Rest", "A mellow band of sound, like a waterfall far down the valley.", N),
 "cinza": ("Grey Noise", "Even Sound Tuned to Your Ears", "Shaped so that low and high sounds feel equally loud.", N),
 "azul": ("Blue Noise", "Light Airy Sound for Rest", "An airy, bright layer of sound. Start with the volume low.", N),
 "violeta": ("Violet Noise", "Crisp High Sound for Masking", "The brightest of the noise colors. Start with the volume low.", N),
 "mar": ("Ocean Waves", "Slow Night Tide for Deep Rest", "Long waves arriving, breaking and pulling back into the dark.", W),
 "riacho": ("Forest Stream", "Running Water for Deep Rest", "Shallow water moving over stones, on and on.", W),
 "grilos": ("Night Crickets", "Warm Country Night for Rest", "A field of crickets on a windless evening.", W),
 "vento": ("Night Wind", "Slow Gusts for Deep Rest", "Wind that swells, passes the house and fades again.", W),
 "lareira": ("Fireplace", "Low Embers and Soft Crackle", "Glowing embers with a small crackle now and then.", A),
 "aviao": ("Airplane Cabin", "Cruising Hum for Deep Rest", "The steady hum of a long flight with the lights off.", A),
 "ventilador": ("Fan Sound", "Constant Hum for Deep Rest", "A bedroom fan that never stops, without the cold air.", A),
 "coracao": ("Slow Heartbeat", "Calm Steady Pulse for Rest", "A quiet pulse at a resting pace over a faint hush.", A),
 "f432": ("432 Hz", "Soft Drone for Deep Rest", "A rounded 432 Hz drone that breathes very slowly.", H),
 "f528": ("528 Hz", "Warm Drone for Deep Rest", "A warm 528 Hz drone over a faint, soft background.", H),
 "f174": ("174 Hz", "Low Drone for Deep Rest", "One of the lowest tones on this channel, slow and dark.", H),
 "f285": ("285 Hz", "Steady Drone for Deep Rest", "A plain, steady 285 Hz drone with nothing to follow.", H),
 "f396": ("396 Hz", "Mellow Drone for Deep Rest", "A mellow 396 Hz drone for switching off after a long shift.", H),
 "f639": ("639 Hz", "Airy Drone for Deep Rest", "A light 639 Hz drone kept low in the mix.", H),
 "f741": ("741 Hz", "Clear Drone for Deep Rest", "A clear 741 Hz drone. Best at a very low volume.", H),
 "f777": ("777 Hz", "Gentle Drone for Deep Rest", "A gentle 777 Hz drone that stays the same all the way through.", H),
 "f888": ("888 Hz", "High Soft Drone for Deep Rest", "A higher, softer tone. Best at a very low volume.", H),
 "delta": ("Delta 2 Hz", "PURE Binaural Sync, No Noise", "PURE version: two tones only, 2 Hz apart. Stereo headphones required.", B),
 "teta": ("Theta 5 Hz", "PURE Binaural Sync, No Noise", "PURE version: two tones only, 5 Hz apart. Stereo headphones required.", B),
 "deltamar": ("Deep Delta 1.5 Hz", "PURE Binaural Sync, No Noise", "PURE version: two tones only, 1.5 Hz apart. Stereo headphones required.", B),
 "delta_mix": ("Delta 2 Hz", "Binaural Sync + Soft Noise", "MIXED version: a 2 Hz beat under soft noise. Stereo headphones required.", B),
 "teta_mix": ("Theta 5 Hz", "Binaural Sync + Soft Noise", "MIXED version: a 5 Hz beat under soft noise. Stereo headphones required.", B),
}
# Os dias sao trocados em relacao ao Midnight Rain: os dois canais nunca lancam o mesmo som no mesmo dia.
POPULARES = ["delta_mix", "janela", "barraca", "delta", "marrom", "chuva", "f528", "trovao", "f432"]   # os 5 ultimos sairam no lote de estreia
NOVOS = ["mar", "f174", "ventilador", "verde", "lareira", "teta", "carro", "f639", "cinza", "aviao", "f396", "riacho", "rosa", "teta_mix",
         "vento", "f777", "branco", "coracao", "f285", "grilos", "deltamar", "azul", "f741", "violeta", "f888"]
INICIO = dt.date(2026, 12, 26)

def som_do_dia(dia):
    n = (dia - INICIO).days; lista = NOVOS if n % 2 == 0 else POPULARES
    return lista[n // 2 % len(lista)]
def modelo_do_dia(dia):
    n = (dia - INICIO).days
    return MODELOS[(n + n // 50) % len(MODELOS)]
# Frase da noite nos 1:30 da abertura: escritas para o canal, inspiradas em ensinamentos budistas
# (atencao a respiracao, desapego, impermanencia, bondade amorosa). Nao sao citacoes de Buda.
FRASES = ["May you be safe. May you sleep in peace.", "Breathe in calm. Breathe out the day.", "Everything passes. Let this day pass too.",
    "Thoughts are clouds. Let them drift by.", "Let go of today. Tonight is for rest.", "Peace begins with one slow breath.",
    "Be kind to yourself. Rest is part of the path.", "Like still water, let your mind grow clear.", "This moment is enough. You are enough.",
    "May all beings sleep peacefully tonight.", "Set down what is heavy. Morning can wait.", "A quiet mind is a gentle place to sleep.",
    "Nothing to hold. Nowhere to be. Just rest.", "With a loving heart, sleep comes softly.", "Let compassion be your blanket tonight.",
    "Every night is a chance to begin again."]
def frase_do_dia(dia): return FRASES[(dia - INICIO).days % len(FRASES)]
def titulo(som):
    nome, fim, _, _ = SONS[som]; return f"{nome} for Sleep | Black Screen 10 Hours | {fim}"[:100]
def descricao(som):
    nome, _, texto, _ = SONS[som]
    return f"""{nome} for sleep. The picture fades away and the BLACK SCREEN starts at 1:30, then stays dark for the rest of the 10 hours.

{texto}

Made for light sleepers, night shift workers and anyone who needs a dark, quiet room.

0:00 The lights go down
1:30 Black screen until the end

The world is awake. You can rest now.

Night Studio Sleep posts new sleep sounds every day. Subscribe and keep one ready for your next rest.

Keep the volume low and comfortable. This is relaxation audio, not a medical treatment. The sound is digitally generated.

#blackscreen #sleepsounds #deepsleep"""
def tags(som):
    n = SONS[som][0].lower()
    return [n, n + " for sleep", n + " black screen", "black screen", "sleep sounds", "10 hours", "night shift sleep", "day sleeper", "night studio sleep"]
# Uma playlist por som, como no Midnight Rain (so variacoes do mesmo som ou da mesma frequencia ficam juntas)
FAMILIA = {"barraca": "chuva", "carro": "chuva", "deltamar": "delta", "delta_mix": "delta", "teta_mix": "teta"}
NOMES = {"chuva": "Rain Sounds", "delta": "Delta Waves Binaural Sync", "teta": "Theta Waves Binaural Sync"}
def playlist(som):
    s = FAMILIA.get(som, som); return f"{NOMES.get(s, SONS[s][0])} for Sleep | 10 Hours Black Screen"
def descricao_playlist(som):
    s = FAMILIA.get(som, som)
    texto = {"delta": "Binaural delta beats for sleep. Stereo headphones required.", "teta": "Binaural theta beats for sleep. Stereo headphones required.",
             "chuva": "Gentle rain, rain on a tent and rain in a car."}.get(s, SONS[s][2])
    return f"{texto} Every video is 10 hours long, with a BLACK SCREEN after 1:30. New sleep sounds every day on Night Studio Sleep."
ANTIGAS = [f"{g} | 10 Hours Black Screen" for g in (R, N, W, H, B, A)]   # agrupadas: o organizar.py converte
