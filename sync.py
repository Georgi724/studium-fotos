"""Holt neue Tafelfotos aus Supabase Storage ins Repo und löscht sie danach in Supabase."""
import os, json, urllib.request, urllib.parse, pathlib

URL = os.environ['SUPABASE_URL'].rstrip('/')
KEY = os.environ['SUPABASE_SERVICE_ROLE_KEY']
H = {'apikey': KEY, 'Authorization': 'Bearer ' + KEY}

def req(method, path, body=None, headers=None):
    h = dict(H, **(headers or {}))
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    r = urllib.request.Request(URL + path, data=data, method=method, headers=h)
    with urllib.request.urlopen(r) as resp:
        return resp.read()

rows = json.loads(req('GET', '/rest/v1/photos?synced=eq.false&select=id,path,day,course,taken_at&order=taken_at'))
print(len(rows), 'neue Fotos')
done = []
for r in rows:
    q = urllib.parse.quote(r['path'])
    try:
        blob = req('GET', '/storage/v1/object/tafel/' + q)
    except Exception as e:
        print('Fehler beim Laden', r['path'], e); continue
    out = pathlib.Path('fotos') / f"{r['day']}_{r['course']}" / pathlib.Path(r['path']).name
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    done.append(r)
    print('gespeichert', out)

pathlib.Path('.synced.json').write_text(json.dumps([{'id': r['id'], 'path': r['path']} for r in done]))
