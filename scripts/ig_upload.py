# Publish a short as an Instagram Reel on the account linked to the Facebook Page of its language
# (Instagram API with Facebook Login, resumable upload: no public URL needed).
# Uses credenciales/facebook.json ({"es": {"token", "ig_id"}, ...}) written by fb_token.py.
# usage: python3 -I ig_upload.py <es|en> <video.mp4> <meta.json>      → prints the Reel URL
import calendar, json, os, sys, time, urllib.parse, urllib.request

V = "v27.0"
lang, video, meta_f = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
acc = json.load(open(os.path.join(HERE, "..", "credenciales", "facebook.json")))[lang]
if not acc.get("ig_id"): sys.exit(f"la página {lang} no tiene Instagram vinculado")
meta, tok, ig = json.load(open(meta_f)), acc["token"], acc["ig_id"]

def call(url, data=None, headers=None, body=None):
    if data is not None: body = urllib.parse.urlencode({**data, "access_token": tok}).encode()
    elif body is None: url += ("&" if "?" in url else "?") + "access_token=" + urllib.parse.quote(tok)
    req = urllib.request.Request(url, data=body, headers=headers or {}, method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=300) as r: return json.load(r)
    except urllib.error.HTTPError as e:  # never echo the token
        raise RuntimeError(f"Instagram respondió {e.code}: {e.read().decode()[:400]}")

G = f"https://graph.facebook.com/{V}"
caption = (meta["title"].split(" #")[0] + "\n\n" + meta["description"])[:2200]
def upload():
    """Create the container, send the file and wait; returns the container id or None if Instagram failed to process it."""
    c = call(f"{G}/{ig}/media", {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true"})
    call(c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{V}/{c['id']}", body=open(video, "rb").read(),
         headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(os.path.getsize(video))})
    for _ in range(60):  # Instagram transcodes before it lets you publish
        st = call(f"{G}/{c['id']}?fields=status_code,status")
        if st.get("status_code") == "FINISHED": return c["id"]
        if st.get("status_code") in ("ERROR", "EXPIRED"): print(f"Instagram no procesó el video: {st.get('status')}", file=sys.stderr); return None
        time.sleep(10)
    return None

def already_published():
    """Permalink of a Reel with this caption from the last 3 hours: Instagram sometimes answers 400 after it has published."""
    try: items = call(f"{G}/{ig}/media?fields=caption,permalink,timestamp&limit=10").get("data", [])
    except RuntimeError: return None
    head, now = caption[:80].strip(), time.time()
    for m in items:
        ts = calendar.timegm(time.strptime(m.get("timestamp", "1970-01-01T00:00:00+0000")[:19], "%Y-%m-%dT%H:%M:%S"))
        if (m.get("caption") or "").strip().startswith(head) and now - ts < 3 * 3600: return m.get("permalink") or "publicado"
    return None

def publish():
    cid = upload()
    if not cid: return None
    for _ in range(5):  # "media not ready" and other 400s: retry the SAME container, never a new one
        try:
            mid = call(f"{G}/{ig}/media_publish", {"creation_id": cid})["id"]
            try: return call(f"{G}/{mid}?fields=permalink").get("permalink") or f"publicado (id {mid})"
            except RuntimeError: return f"publicado (id {mid})"
        except RuntimeError as e:
            print(e, file=sys.stderr); time.sleep(20)
            if (url := already_published()): return url
    return None

for attempt in range(3):  # Instagram fails to process now and then (ProcessingFailedError): a fresh container usually works
    url = already_published()  # never post the same Reel twice
    if not url:
        try: url = publish()
        except RuntimeError as e: print(e, file=sys.stderr); url = None
    if url: print(url); break
    time.sleep(30)
else: sys.exit("Instagram no pudo publicar el video tras 3 intentos")
