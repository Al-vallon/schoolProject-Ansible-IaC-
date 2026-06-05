#!/usr/bin/env python3
import http.server
import json
import ssl
import os
import urllib.request

PFSENSE_HOST = os.environ.get('PFSENSE_HOST', '192.168.0.1')
API_KEY_FILE = '/app/api_key'
RULE_DESCR = 'KILL SWITCH block all WAN'
PORT = 8080


HTML = """<!DOCTYPE html>
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kill Switch WAN</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
body { background: #f5f5f5; display: flex; align-items: center; justify-content: center; min-height: 100vh; }
.card { background: white; border-radius: 12px; border: 1px solid #e5e5e5; padding: 2rem; width: 380px; }
.header { display: flex; align-items: center; gap: 10px; margin-bottom: 1.5rem; }
.header h1 { font-size: 16px; font-weight: 500; color: #111; }
.status { border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem; display: flex; align-items: center; gap: 12px; }
.status.active { background: #f0fdf4; border: 1px solid #86efac; }
.status.inactive { background: #fef2f2; border: 1px solid #fca5a5; }
.status.loading { background: #f8fafc; border: 1px solid #e2e8f0; }
.status-dot { width: 10px; height: 10px; border-radius: 50%; }
.status.active .status-dot { background: #22c55e; }
.status.inactive .status-dot { background: #ef4444; }
.status.loading .status-dot { background: #94a3b8; }
.btn { width: 100%; padding: 10px; border-radius: 8px; cursor: pointer; border: 1px solid; }
.btn-danger { background: #fef2f2; border-color: #fca5a5; color: #b91c1c; }
.btn-success { background: #f0fdf4; border-color: #86efac; color: #15803d; }
.log { margin-top: 1rem; font-size: 12px; color: #64748b; }
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <h1>Kill Switch WAN</h1>
  </div>

  <div class="status loading" id="status">
    <div class="status-dot"></div>
    <div>
      <div id="status-label">Chargement...</div>
      <div id="status-sub"></div>
    </div>
  </div>

  <button class="btn" id="btn" onclick="toggle()" disabled>...</button>
  <div class="log" id="log"></div>
</div>

<script>
let currentState = null;

async function fetchStatus() {
  try {
    const r = await fetch('/status');
    const d = await r.json();
    setState(d.status);
  } catch (e) {
    setState('error');
  }
}

function setState(state) {
  currentState = state;

  const statusEl = document.getElementById('status');
  const label = document.getElementById('status-label');
  const sub = document.getElementById('status-sub');
  const btn = document.getElementById('btn');

  statusEl.className = 'status';

  if (state === 'active') {
    statusEl.classList.add('active');
    label.textContent = 'WAN actif';
    sub.textContent = 'Trafic normal';
    btn.textContent = 'Couper le WAN';
    btn.className = 'btn btn-danger';
    btn.disabled = false;

  } else if (state === 'inactive') {
    statusEl.classList.add('inactive');
    label.textContent = 'WAN coupé';
    sub.textContent = 'Internet bloqué';
    btn.textContent = 'Restaurer le WAN';
    btn.className = 'btn btn-success';
    btn.disabled = false;

  } else {
    statusEl.classList.add('loading');
    label.textContent = 'Erreur ou chargement';
    sub.textContent = '';
    btn.disabled = true;
  }
}

async function toggle() {
  const action = currentState === 'active' ? 'activate' : 'deactivate';

  setState('loading');
  try {
    const r = await fetch('/' + action, { method: 'POST' });
    const d = await r.json();

    if (d.ok) {
      setState(action === 'activate' ? 'inactive' : 'active');
      document.getElementById('log').textContent =
        (action === 'activate' ? 'WAN coupé' : 'WAN restauré') +
        ' à ' + new Date().toLocaleTimeString('fr-FR');
    } else {
      document.getElementById('log').textContent = d.error;
      await fetchStatus();
    }

  } catch (e) {
    document.getElementById('log').textContent = 'Erreur réseau';
    await fetchStatus();
  }
}

fetchStatus();
setInterval(fetchStatus, 30000);
</script>
</body>
</html>
"""


def ssl_ctx():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def get_api_key():
    with open(API_KEY_FILE) as f:
        return f.read().strip()


def api_request(method, path, body=None):
    # FIX IMPORTANT : suppression slash final obligatoire
    path = path.rstrip('/')

    url = f"https://{PFSENSE_HOST}/api/v2{path}"

    data = json.dumps(body).encode() if body else None

    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('X-API-Key', get_api_key())
    req.add_header('Content-Type', 'application/json')

    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl_ctx())
    )

    resp = opener.open(req, timeout=10)
    return json.loads(resp.read())


def get_rule():
    try:
        data = api_request('GET', '/firewall/rules')

        for rule in data.get('data', []):
            if rule.get('descr') == RULE_DESCR:
                return rule

        return None

    except Exception:
        return None


def set_rule_disabled(disabled: bool):
    data = api_request('GET', '/firewall/rules')

    rules = data.get('data', [])

    found = False

    for rule in rules:
        if rule.get('descr') == RULE_DESCR:
            rule['disabled'] = disabled
            found = True
            break

    if not found:
        return False, "Règle introuvable"

    # IMPORTANT: on renvoie TOUTES les règles
    api_request('PUT', '/firewall/rules', rules)

    api_request('POST', '/firewall/apply/')

    return True, "OK"


class Handler(http.server.BaseHTTPRequestHandler):

    def send_json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/':
            body = HTML.encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)

        elif self.path == '/status':
            rule = get_rule()

            if not rule:
                self.send_json(200, {'status': 'error'})

            else:
                status = 'active' if rule.get('disabled', False) else 'inactive'
                self.send_json(200, {'status': status})

    def do_POST(self):
        try:
            if self.path == '/activate':
                ok, msg = set_rule_disabled(False)
                return self.send_json(200, {
                    'ok': ok,
                    'error': None if ok else msg
                })

            if self.path == '/deactivate':
                ok, msg = set_rule_disabled(True)
                return self.send_json(200, {
                    'ok': ok,
                    'error': None if ok else msg
                })

            self.send_json(404, {
                'ok': False,
                'error': 'Not found'
            })

        except Exception as e:
            self.send_json(500, {
                'ok': False,
                'error': str(e)
            })

    def log_request(self, code='-', size='-'):
        return
    def log_message(self, format, *args):
        return


if __name__ == '__main__':
    print(f'Kill switch running on port {PORT}')
    http.server.HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()