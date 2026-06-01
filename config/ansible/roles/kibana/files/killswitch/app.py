#!/usr/bin/env python3
import http.server
import json
import ssl
import os
import urllib.request
from datetime import datetime

PFSENSE_HOST = os.environ.get('PFSENSE_HOST', '192.168.0.1')
API_KEY_FILE = '/app/api_key'
RULE_DESCR   = 'KILL SWITCH block all WAN'
PORT         = 8080

HTML = """<!DOCTYPE html>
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
.status-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.status.active .status-dot { background: #22c55e; }
.status.inactive .status-dot { background: #ef4444; }
.status.loading .status-dot { background: #94a3b8; }
.status-label { font-size: 14px; font-weight: 500; }
.status.active .status-label { color: #15803d; }
.status.inactive .status-label { color: #b91c1c; }
.status.loading .status-label { color: #64748b; }
.status-sub { font-size: 12px; opacity: 0.8; }
.status.active .status-sub { color: #15803d; }
.status.inactive .status-sub { color: #b91c1c; }
.btn { width: 100%; padding: 10px; border-radius: 8px; font-size: 14px; font-weight: 500; cursor: pointer; border: 1px solid; transition: opacity 0.1s; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-danger { background: #fef2f2; border-color: #fca5a5; color: #b91c1c; }
.btn-success { background: #f0fdf4; border-color: #86efac; color: #15803d; }
.log { margin-top: 1rem; font-size: 12px; color: #64748b; border-top: 1px solid #f1f5f9; padding-top: 0.75rem; min-height: 24px; }
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#64748b" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
    <h1>Kill Switch WAN</h1>
  </div>
  <div class="status loading" id="status">
    <div class="status-dot"></div>
    <div>
      <div class="status-label" id="status-label">Chargement...</div>
      <div class="status-sub" id="status-sub"></div>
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
  } catch(e) {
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
    sub.textContent = 'Trafic internet normal';
    btn.textContent = 'Couper le WAN';
    btn.className = 'btn btn-danger';
    btn.disabled = false;
  } else if (state === 'inactive') {
    statusEl.classList.add('inactive');
    label.textContent = 'WAN coupé';
    sub.textContent = 'Tout le trafic internet est bloqué';
    btn.textContent = 'Restaurer le WAN';
    btn.className = 'btn btn-success';
    btn.disabled = false;
  } else {
    statusEl.classList.add('loading');
    label.textContent = state === 'error' ? 'Erreur de connexion' : 'Chargement...';
    sub.textContent = state === 'error' ? 'Impossible de joindre pfSense' : '';
    btn.textContent = '...';
    btn.disabled = true;
  }
}

async function toggle() {
  const action = currentState === 'active' ? 'activate' : 'deactivate';
  setState('loading');
  document.getElementById('btn').disabled = true;
  try {
    const r = await fetch('/' + action, { method: 'POST' });
    const d = await r.json();
    if (d.ok) {
      setState(action === 'activate' ? 'inactive' : 'active');
      const now = new Date().toLocaleTimeString('fr-FR');
      const msg = action === 'activate' ? 'WAN coupé' : 'WAN restauré';
      document.getElementById('log').textContent = msg + ' à ' + now;
    } else {
      document.getElementById('log').textContent = 'Erreur : ' + d.error;
      await fetchStatus();
    }
  } catch(e) {
    document.getElementById('log').textContent = 'Erreur réseau';
    await fetchStatus();
  }
}

fetchStatus();
setInterval(fetchStatus, 30000);
</script>
</body>
</html>"""


def ssl_ctx():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx

def get_api_key():
    with open(API_KEY_FILE) as f:
        return f.read().strip()

def api_request(method, path, body=None):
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
    data = api_request('GET', '/firewall/rule/')
    for rule in data.get('data', []):
        if rule.get('descr') == RULE_DESCR:
            return rule
    return None

def set_rule_disabled(disabled):
    rule = get_rule()
    if not rule:
        return False, 'Règle introuvable dans pfSense'
    api_request('PATCH', f'/firewall/rule/{rule["id"]}', {'disabled': disabled})
    api_request('POST', '/firewall/apply/')
    return True, 'OK'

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
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(body))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == '/status':
            try:
                rule = get_rule()
                if rule is None:
                    self.send_json(200, {'status': 'error', 'message': 'Règle introuvable'})
                else:
                    status = 'inactive' if rule.get('disabled', False) else 'active'
                    self.send_json(200, {'status': status})
            except Exception as e:
                self.send_json(500, {'status': 'error', 'message': str(e)})

    def do_POST(self):
        if self.path in ('/activate', '/deactivate'):
            disabled = self.path == '/deactivate'
            try:
                ok, msg = set_rule_disabled(disabled)
                self.send_json(200, {'ok': ok, 'error': msg if not ok else None})
            except Exception as e:
                self.send_json(500, {'ok': False, 'error': str(e)})

    def log_message(self, format, *args):
        pass

if __name__ == '__main__':
    print(f'Kill switch UI on port {PORT}')
    http.server.HTTPServer(('0.0.0.0', PORT), Handler).serve_forever()