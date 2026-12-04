"""Trigger a Coolify redeploy.

Credentials come from the shared C:\\Code\\.coolify.env (one level above this
repo, never committed), which every repo that deploys to Coolify reads:

    COOLIFY_URL=http://192.168.3.60:8000
    COOLIFY_TOKEN=<api token>

A .coolify.env next to this script (gitignored) is still read afterwards and
overrides any of those values, including COOLIFY_APP_UUID.

Prints deployment status only — never the token.
"""
import json
import os
import sys
import urllib.request

APP_UUID = 'hexai79bjbdd9ng1d9r5b72q'   # fleamarket-analytics in Coolify (not a secret)

here = os.path.dirname(os.path.abspath(__file__))
files = [os.path.join(here, '..', '.coolify.env'), os.path.join(here, '.coolify.env')]

cfg = {'COOLIFY_APP_UUID': APP_UUID}
found = False
for path in files:
    try:
        for line in open(path, encoding='utf-8'):
            if '=' in line and not line.strip().startswith('#'):
                k, v = line.strip().split('=', 1)
                cfg[k.strip()] = v.strip()
        found = True
    except FileNotFoundError:
        pass
if not found:
    sys.exit('.coolify.env not found - expected the shared one at '
             + os.path.normpath(files[0]))

missing = [k for k in ('COOLIFY_URL', 'COOLIFY_TOKEN', 'COOLIFY_APP_UUID') if not cfg.get(k)]
if missing:
    sys.exit(f'.coolify.env missing: {", ".join(missing)}')

url = f"{cfg['COOLIFY_URL'].rstrip('/')}/api/v1/deploy?uuid={cfg['COOLIFY_APP_UUID']}"
req = urllib.request.Request(url, method='POST', headers={
    'Authorization': f"Bearer {cfg['COOLIFY_TOKEN']}",
    'Accept': 'application/json',
})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        body = json.loads(r.read().decode('utf-8'))
        print('deploy triggered:', json.dumps(body)[:300])
except urllib.error.HTTPError as e:
    print(f'HTTP {e.code}: {e.read().decode()[:300]}')
    sys.exit(1)
