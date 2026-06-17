#!/usr/bin/env python3
import http.server
import json
import ssl
import os
import urllib.request

PFSENSE_HOSTS = json.loads(os.environ['PFSENSE_HOSTS'])
PFSENSE_LABELS = json.loads(os.environ.get('PFSENSE_LABELS', '[]'))
API_KEYS_FILE = '/app/api_keys.json'
RULE_DESCR = 'KILL SWITCH block all WAN'
PORT = 8080


HTML = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kill Switch WAN</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, sans-serif; }
body { background: #f5f5f5; display: flex; align-items: center; justify-content: center; min-height: 100vh; padding: 2rem; }
.page { display: flex; flex-direction: column; gap: 1.5rem; width: 100%; max-width: 820px; }
h1 { font-size: 18px; font-weight: 600; color: #111; text-align: center; }
.cards { display: flex; gap: 1.5rem; flex-wrap: wrap; justify-content: center; }
.card { background: white; border-radius: 12px; border: 1px solid #e5e5e5; padding: 1.5rem; width: 360px; }
.card-title { font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 1rem; }
.status { border-radius: 8px; padding: 1rem; margin-bottom: 1rem; display: flex; align-items: center; gap: 12px; }
.status.active { background: #f0fdf4; border: 1px solid #86efac; }
.status.inactive { background: #fef2f2; border: 1px solid #fca5a5; }
.status.loading { background: #f8fafc; border: 1px solid #e2e8f0; }
.status-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.status.active .status-dot { background: #22c55e; }
.status.inactive .status-dot { background: #ef4444; }
.status.loading .status-dot { background: #94a3b8; }
.btn { width: 100%; padding: 10px; border-radius: 8px; cursor: pointer; border: 1px solid; font-size: 14px; }
.btn-danger { background: #fef2f2; border-color: #fca5a5; color: #b91c1c; }
.btn-success { background: #f0fdf4; border-color: #86efac; color: #15803d; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.log { margin-top: 0.75rem; font-size: 12px; color: #64748b; min-height: 1rem; }
</style>
</head>
<body>
<div class="page">
  <h1>Kill Switch WAN</h1>
  <div class="cards" id="cards"></div>
</div>

<script>
const hosts = HOSTS_JSON;
const labels = LABELS_JSON;
const states = {};

function cardId(i) { return 'card-' + i; }
function statusId(i) { return 'status-' + i; }
function labelId(i) { return 'label-' + i; }
function subId(i) { return 'sub-' + i; }
function btnId(i) { return 'btn-' + i; }
function logId(i) { return 'log-' + i; }

function buildCards() {
  const container = document.getElementById('cards');
  hosts.forEach((host, i) => {
    const label = labels[i] || host;
    container.innerHTML += `
      <div class="card" id="${cardId(i)}">
        <div class="card-title">${label}</div>
        <div class="status loading" id="${statusId(i)}">
          <div class="status-dot"></div>
          <div>
            <div id="${labelId(i)}">Chargement...</div>
            <div id="${subId(i)}"></div>
          </div>
        </div>
        <button class="btn" id="${btnId(i)}" onclick="toggle(${i})" disabled>...</button>
        <div class="log" id="${logId(i)}"></div>
      </div>`;
  });
}

function setState(i, state) {
  states[i] = state;
  const statusEl = document.getElementById(statusId(i));
  const labelEl = document.getElementById(labelId(i));
  const subEl = document.getElementById(subId(i));
  const btn = document.getElementById(btnId(i));

  statusEl.className = 'status';

  if (state === 'active') {
    statusEl.classList.add('active');
    labelEl.textContent = 'WAN actif';
    subEl.textContent = 'Trafic normal';
    btn.textContent = 'Couper le WAN';
    btn.className = 'btn btn-danger';
    btn.disabled = false;
  } else if (state === 'inactive') {
    statusEl.classList.add('inactive');
    labelEl.textContent = 'WAN coupé';
    subEl.textContent = 'Internet bloqué';
    btn.textContent = 'Restaurer le WAN';
    btn.className = 'btn btn-success';
    btn.disabled = false;
  } else {
    statusEl.classList.add('loading');
    labelEl.textContent = 'Erreur';
    subEl.textContent = '';
    btn.textContent = '...';
    btn.disabled = true;
  }
}

async function fetchStatus() {
  try {
    const r = await fetch('/status');
    const d = await r.json();
    d.hosts.forEach((h, i) => setState(i, h.status));
  } catch (e) {
    hosts.forEach((_, i) => setState(i, 'error'));
  }
}

async function toggle(i) {
  const action = states[i] === 'active' ? 'activate' : 'deactivate';
  setState(i, 'loading');

  try {
    const r = await fetch(`/${action}?idx=${i}`, { method: 'POST' });
    const d = await r.json();

    if (d.ok) {
      setState(i, action === 'activate' ? 'inactive' : 'active');
      document.getElementById(logId(i)).textContent =
        (action === 'activate' ? 'WAN coupé' : 'WAN restauré') +
        ' à ' + new Date().toLocaleTimeString('fr-FR');
    } else {
      document.getElementById(logId(i)).textContent = d.error;
      await fetchStatus();
    }
  } catch (e) {
    document.getElementById(logId(i)).textContent = 'Erreur réseau';
    await fetchStatus();
  }
}

buildCards();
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


def get_api_keys():
    with open(API_KEYS_FILE) as f:
        return json.load(f)


def api_request(host, method, path, body=None):
    path = path.rstrip('/')
    url = f"https://{host}/api/v2{path}"

    data = json.dumps(body).encode() if body else None

    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('X-API-Key', get_api_keys()[host])
    req.add_header('Content-Type', 'application/json')

    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl_ctx())
    )

    resp = opener.open(req, timeout=10)
    return json.loads(resp.read())


def get_host_status(host):
    try:
        data = api_request(host, 'GET', '/firewall/rules')
        for rule in data.get('data', []):
            if rule.get('descr') == RULE_DESCR:
                return 'active' if rule.get('disabled', False) else 'inactive'
        return 'error'
    except Exception:
        return 'error'


def set_host_rule_disabled(host, disabled):
    try:
        data = api_request(host, 'GET', '/firewall/rules')
        for rule in data.get('data', []):
            if rule.get('descr') == RULE_DESCR:
                api_request(host, 'PATCH', '/firewall/rule', {
                    'id': rule['id'],
                    'disabled': disabled,
                })
                api_request(host, 'POST', '/firewall/apply/')
                return True, 'OK'
        return False, 'Règle introuvable'
    except Exception as e:
        return False, str(e)


def render_html():
    html = HTML.replace('HOSTS_JSON', json.dumps(PFSENSE_HOSTS))
    html = html.replace('LABELS_JSON', json.dumps(PFSENSE_LABELS))
    return html


def parse_idx(path):
    if '?idx=' in path:
        try:
            return int(path.split('?idx=')[1])
        except ValueError:
            pass
    return None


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
            body = render_html().encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)

        elif self.path == '/status':
            hosts_status = [
                {'host': h, 'label': PFSENSE_LABELS[i] if i < len(PFSENSE_LABELS) else h,
                 'status': get_host_status(h)}
                for i, h in enumerate(PFSENSE_HOSTS)
            ]
            self.send_json(200, {'hosts': hosts_status})

    def do_POST(self):
        try:
            base = self.path.split('?')[0]
            idx = parse_idx(self.path)

            if idx is None or idx >= len(PFSENSE_HOSTS):
                return self.send_json(400, {'ok': False, 'error': 'Index invalide'})

            host = PFSENSE_HOSTS[idx]

            if base == '/activate':
                ok, msg = set_host_rule_disabled(host, False)
            elif base == '/deactivate':
                ok, msg = set_host_rule_disabled(host, True)
            else:
                return self.send_json(404, {'ok': False, 'error': 'Not found'})

            self.send_json(200, {'ok': ok, 'error': None if ok else msg})

        except Exception as e:
            self.send_json(500, {'ok': False, 'error': str(e)})

    def log_request(self, code='-', size='-'):
        return

    def log_message(self, fmt, *args):
        return


if __name__ == '__main__':
    print(f'Kill switch running on port {PORT}')
    http.server.HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()
