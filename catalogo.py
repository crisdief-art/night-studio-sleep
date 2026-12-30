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
 "tempestade": ("Heavy Storm", "Real Thunder, Rain and Wind", "Hard rain, wind around the walls and thunder that rolls in and moves on.", R),
 "chuvaforte": ("Heavy Rain", "Real Downpour, No Thunder", "A dense, even downpour that covers voices, traffic and doors.", R),
 "mata": ("Forest Rain", "Light Rain and Far Thunder", "Light rain falling outdoors, a small breeze and a rare rumble far away.", R),
 "trovaolonge": ("Distant Thunder", "Soft Rain and Low Rumbles", "Quiet rain while a storm fades on the horizon. No sharp cracks.", R),
 "chuvavento": ("Rain and Wind", "Real Gusts on a Stormy Night", "Rain that swells with every gust and settles again.", R),
 "nevasca": ("Blizzard", "Howling Wind and Blowing Snow", "A winter blizzard howling outside while the room stays warm.", R),
 "neve": ("Snow Storm", "Heavy Winter Wind for Rest", "Powerful gusts of winter wind over deep snow.", R),
}
# Ritmo (27/12/2026): um video a cada 48 horas, e o longo do TikTok junto; as chamadas curtas seguem todo dia, com o som do ultimo video.
# Publico: quem trabalha a noite e dorme de dia. Primeiro os sons que cobrem o barulho do dia. Nunca coincide com o Midnight Rain no mesmo dia.
INICIO, VIRADA = dt.date(2026, 12, 26), dt.date(2026, 12, 28)
ESCALA = ["delta_mix", "neve", "chuvaforte", "branco", "aviao", "marrom", "nevasca", "ventilador", "chuvavento", "teta", "trovaolonge", "verde", "barraca",
          "delta", "janela", "rosa", "mata", "f528", "lareira", "tempestade", "deltamar", "carro", "cinza", "chuva", "f396", "mar", "f174", "trovao", "teta_mix",
          "vento", "f432", "riacho", "grilos", "f639", "azul", "coracao", "f285", "f741", "violeta", "f888", "f777"]
NO_CANAL = ["marrom", "trovao", "f432", "tempestade", "mar", "chuva", "f528"]   # ja publicados ate 27/12
ANTES = {dt.date(2026, 12, 26): "mar", dt.date(2026, 12, 27): "tempestade"}

def dia_de_video(dia): return dia < VIRADA or (dia - VIRADA).days % 2 == 0
def som_do_dia(dia):
    """Nos dias sem video longo, devolve um som que ja esta no canal (usado pelo Short e pela chamada curta)."""
    if dia < VIRADA: return ANTES[max(dia, min(ANTES))]
    n = (dia - VIRADA).days // 2; return ESCALA[n % len(ESCALA)] if dia_de_video(dia) else NO_CANAL[n % len(NO_CANAL)]
def origem(som):
    import natureza
    return natureza.creditos(som) if som in natureza.CENAS else "The sound is digitally generated."
def credito_video(som):
    import cenas
    return cenas.credito(som)
def modelo_do_dia(dia):
    n = (dia - INICIO).days
    return MODELOS[(n + n // 50) % len(MODELOS)]
# Frase da noite nos 1:30 da abertura: escritas para o canal, inspiradas em ensinamentos budistas
# (atencao a respiracao, desapego, impermanencia, bondade amorosa). Nao sao citacoes de Buda.
FRASES = [
    'May you be safe. May you sleep in peace.',
    'Breathe in calm. Breathe out the day.',
    'Everything passes. Let this day pass too.',
    'Thoughts are clouds. Let them drift by.',
    'Let go of today. Tonight is for rest.',
    'Peace begins with one slow breath.',
    'Be kind to yourself. Rest is part of the path.',
    'Like still water, let your mind grow clear.',
    'This moment is enough. You are enough.',
    'May all beings sleep peacefully tonight.',
    'Set down what is heavy. Morning can wait.',
    'A quiet mind is a gentle place to sleep.',
    'Nothing to hold. Nowhere to be. Just rest.',
    'With a loving heart, sleep comes softly.',
    'Let compassion be your blanket tonight.',
    'Every night is a chance to begin again.',
    'You did enough today. Let the night hold you.',
    'One breath in. One breath out. That is all.',
    'The moon asks for nothing. Neither does the night.',
    'Let your shoulders fall. Let your heart be light.',
    'What you release tonight cannot weigh on tomorrow.',
    'Rest like a mountain, steady and still.',
    'The river does not hurry. Neither should you.',
    'May your mind be soft and your sleep be deep.',
    'Loosen your grip. The day is already gone.',
    'Kindness to yourself is where peace begins.',
    'Be here, in this breath, in this quiet.',
    'Every wave returns to the sea. Return to rest.',
    'Forgive the day. It did its best, and so did you.',
    'There is no race tonight. Only stillness.',
    'A calm heart sleeps anywhere.',
    'Let silence be your teacher tonight.',
    'The lotus closes at night. You can rest too.',
    'Leave the day at the door. Come in and rest.',
    'May kindness follow you into your dreams.',
    'Nothing lasts, not even a hard day.',
    'Listen to your breath. It knows the way home.',
    'Let each thought pass like a slow boat.',
    'You are not your worries. You are the quiet sky.',
    'Tonight, choose peace over answers.',
    'Rest gently. The world can turn without you.',
    'A single candle of kindness warms the whole night.',
    'Come back to the breath. It is always waiting.',
    'Want less for a moment. Feel how light it is.',
    'May you be well. May your heart be at ease.',
    'Stillness is not empty. It is full of rest.',
    'Let the night be soft with you.',
    'You can put the story down now.',
    'Gratitude is a warm place to fall asleep.',
    'Slow breath, soft eyes, quiet mind.',
    'The path is long. Tonight, simply rest beside it.',
    'Clouds move. The sky stays. You are the sky.',
    'Wish yourself well, then close your eyes.',
    'Every ending is gentle when you let go.',
    'May those you love sleep well tonight too.',
    'Peace is not far. It is one breath away.',
    'Be as patient as the moon.',
    'You carried a lot today. Set it down here.',
    'Let the dark be kind. Let the quiet be enough.',
    'Tomorrow is not here yet. Tonight is yours.',
    'With each breath, a little lighter.',
    'A gentle heart needs no armor to sleep.',
    'Rest now. Growing happens in the quiet too.',
    'Let the mind settle, like snow on still ground.',
    'You do not have to fix anything tonight.',
    'May your sleep be calm and your waking be bright.',
    'See the thought. Smile at it. Let it go.',
    'The tree rests in winter. You may rest tonight.',
    'Speak softly to yourself tonight.',
    'All things change. Even this restless hour.',
    'Let go a little. Then a little more.',
    'Empty hands sleep best.',
    'May peace fill this room, and then the world.',
    'Walk slowly out of the day and into the night.',
    'A thankful heart grows quiet easily.',
    'Notice the quiet between two breaths.',
    'Nothing is missing from this moment.',
    'Lay down your judgments with your day.',
    'The stars are in no hurry. Rest with them.',
    'Be a friend to yourself tonight.',
    'Your breath is a small boat. Let it carry you.',
    'Even the busiest bee returns to rest.',
    'Trade your worries for one slow breath.',
    'May you meet yourself with tenderness.',
    'Drop by drop, the mind becomes calm.',
    'Let this night wash the day away.',
    'Sleep is a way of trusting the world.',
    'Soften your face. Soften your thoughts.',
    'The garden grows while you sleep.',
    'May every tired heart find rest tonight.',
    'Quiet the wanting, and the night turns gentle.',
]
def frase_do_dia(dia): return FRASES[(dia - INICIO).days % len(FRASES)]
def titulo(som):
    nome, fim, _, pl = SONS[som]; return f"{nome} | Day Sleep for Night Shift Workers | 10 Hours Black Screen" + (" | " + fim.split(",")[0] if pl == B else "")
def descricao(som):
    nome, _, texto, _ = SONS[som]
    return f"""{nome} for day sleep after a night shift. The picture fades away and the BLACK SCREEN starts at 1:30, then stays dark for the rest of the 10 hours.

{texto}

Made for night shift workers who sleep while the world is awake: nurses, drivers, guards, bakers and everyone who comes home at sunrise. Just as good for light sleepers at night.

0:00 The lights go down
1:30 Black screen until the end

The world is awake. You can rest now.

Night Studio Sleep posts new sleep sounds every other day. Subscribe and keep one ready for your next rest.

Keep the volume low and comfortable. This is relaxation audio, not a medical treatment. {origem(som)}{credito_video(som)}

#blackscreen #sleepsounds #deepsleep"""
def tags(som):
    n = SONS[som][0].lower()
    return [n, n + " for sleep", n + " black screen", "black screen", "sleep sounds", "10 hours", "night shift sleep", "day sleep", "day sleeper", "night shift workers", "sleep during the day", "night studio sleep"]
# Uma playlist por som, como no Midnight Rain (so variacoes do mesmo som ou da mesma frequencia ficam juntas)
FAMILIA = {"mata": "chuva", "trovaolonge": "trovao", "neve": "nevasca", "barraca": "chuva", "carro": "chuva", "deltamar": "delta", "delta_mix": "delta", "teta_mix": "teta"}
NOMES = {"nevasca": "Blizzard and Snow Storm", "chuva": "Rain Sounds", "delta": "Delta Waves Binaural Sync", "teta": "Theta Waves Binaural Sync"}
def playlist(som):
    s = FAMILIA.get(som, som); return f"{NOMES.get(s, SONS[s][0])} for Sleep | 10 Hours Black Screen"
def descricao_playlist(som):
    s = FAMILIA.get(som, som)
    texto = {"delta": "Binaural delta beats for sleep. Stereo headphones required.", "teta": "Binaural theta beats for sleep. Stereo headphones required.",
             "chuva": "Gentle rain, forest rain, rain on a tent and rain in a car.",
             "nevasca": "Winter blizzards and heavy snow storms."}.get(s, SONS[s][2])
    return f"{texto} Every video is 10 hours long, with a BLACK SCREEN after 1:30. New sleep sounds every other day on Night Studio Sleep."
ANTIGAS = [f"{g} | 10 Hours Black Screen" for g in (R, N, W, H, B, A)]   # agrupadas: o organizar.py converte
