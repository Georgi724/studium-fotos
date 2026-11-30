"""Nach erfolgreichem Push: in Supabase als synchronisiert markieren und Dateien löschen."""
import os, json, urllib.request
URL = os.environ['SUPABASE_URL'].rstrip('/')
KEY = os.environ['SUPABASE_SERVICE_ROLE_KEY']
H = {'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'}
done = json.load(open('.synced.json'))
if done:
    ids = ','.join(str(d['id']) for d in done)
    r = urllib.request.Request(f"{URL}/rest/v1/photos?id=in.({ids})", data=json.dumps({'synced': True}).encode(), method='PATCH', headers=H)
    urllib.request.urlopen(r).read()
    r = urllib.request.Request(f"{URL}/storage/v1/object/tafel", data=json.dumps({'prefixes': [d['path'] for d in done]}).encode(), method='DELETE', headers=H)
    urllib.request.urlopen(r).read()
print('fertig:', len(done))
