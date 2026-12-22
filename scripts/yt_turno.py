# Which languages may upload to YouTube in this slot. The API quota (10,000 units/day per Google Cloud project, ~1,600 per
# upload) fits 6 uploads a day: es and en upload every slot, and the other languages take turns, YT_NUEVOS per slot
# (default 1 → with de da ko ja each one gets a YouTube video every 2 days). Facebook and Instagram are not affected.
# Set the repo variable YT_NUEVOS=todos once Google approves more quota.
# usage: python3 -I scripts/yt_turno.py            → prints the languages, e.g. «es en ko»
#        python3 -I scripts/yt_turno.py <idioma>   → exit 0 if it is its turn, 3 if not
import datetime, os, sys

FIJOS = ("es", "en")

def turno(idiomas=None, franja=None, nuevos=None, hoy=None):
    idiomas = (idiomas or os.environ.get("IDIOMAS") or "es en").split()
    franja = franja or os.environ.get("FRANJA") or "12"
    nuevos = (nuevos or os.environ.get("YT_NUEVOS") or "1").strip()
    hoy = hoy or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).date()  # Ecuador
    fijos = [l for l in idiomas if l in FIJOS]
    otros = [l for l in idiomas if l not in FIJOS]
    if nuevos == "todos" or not otros: return fijos + otros
    n = max(0, min(int(nuevos), len(otros)))
    slot = hoy.toordinal() * 2 + (0 if franja == "12" else 1)  # 12 and 19 are consecutive turns
    return fijos + [otros[(slot * n + i) % len(otros)] for i in range(n)]

if __name__ == "__main__":
    t = turno()
    if len(sys.argv) > 1:
        sys.exit(0 if sys.argv[1] in t else 3)
    print(" ".join(t))
