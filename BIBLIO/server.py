#!/usr/bin/env python3
"""
Biblio — serveur local avec API REST de persistance
  GET  /api/refs          → liste des références (JSON)
  POST /api/refs          → sauvegarde des références
  GET  /api/pdf/<id>      → récupère un PDF (base64 JSON)
  POST /api/pdf/<id>      → sauvegarde un PDF (base64 JSON)
  DELETE /api/pdf/<id>    → supprime un PDF
  HEAD /api/pdf/<id>      → vérifie si un PDF existe
"""
import http.server, socketserver, webbrowser, threading
import os, json, re

PORT   = 8765
DIR    = os.path.dirname(os.path.abspath(__file__))
DATA   = os.path.join(DIR, 'data')
PDFS   = os.path.join(DATA, 'pdfs')
REFS_F = os.path.join(DATA, 'refs.json')

os.makedirs(PDFS, exist_ok=True)
if not os.path.exists(REFS_F):
    with open(REFS_F, 'w') as f: f.write('[]')

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIR, **kw)

    def log_message(self, fmt, *args): pass

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', len(body))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def send_ok(self):  self.send_json(200, {'ok': True})
    def send_err(self, msg): self.send_json(400, {'error': msg})

    def read_body(self):
        length = int(self.headers.get('Content-Length', 0))
        return self.rfile.read(length)

    def pdf_path(self, pid):
        return os.path.join(PDFS, f'{pid}.b64')

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,DELETE,HEAD,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_HEAD(self):
        m = re.match(r'^/api/pdf/(\d+)$', self.path)
        if m:
            exists = os.path.exists(self.pdf_path(m.group(1)))
            self.send_response(200 if exists else 404)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
        else:
            super().do_HEAD()

    def do_GET(self):
        if self.path == '/api/refs':
            try:
                with open(REFS_F, 'r') as f: data = json.load(f)
                self.send_json(200, data)
            except Exception as e: self.send_err(str(e))
        else:
            m = re.match(r'^/api/pdf/(\d+)$', self.path)
            if m:
                p = self.pdf_path(m.group(1))
                if os.path.exists(p):
                    with open(p, 'r') as f: b64 = f.read()
                    self.send_json(200, {'data': b64})
                else:
                    self.send_json(404, {'error': 'not found'})
            else:
                super().do_GET()

    def do_POST(self):
        if self.path == '/api/refs':
            try:
                body = json.loads(self.read_body())
                with open(REFS_F, 'w') as f: json.dump(body, f, ensure_ascii=False, indent=2)
                self.send_ok()
            except Exception as e: self.send_err(str(e))
        else:
            m = re.match(r'^/api/pdf/(\d+)$', self.path)
            if m:
                try:
                    body = json.loads(self.read_body())
                    with open(self.pdf_path(m.group(1)), 'w') as f: f.write(body['data'])
                    self.send_ok()
                except Exception as e: self.send_err(str(e))
            else:
                self.send_json(404, {'error': 'not found'})

    def do_DELETE(self):
        m = re.match(r'^/api/pdf/(\d+)$', self.path)
        if m:
            p = self.pdf_path(m.group(1))
            if os.path.exists(p): os.remove(p)
            self.send_ok()
        else:
            self.send_json(404, {'error': 'not found'})


def open_browser():
    webbrowser.open(f'http://localhost:{PORT}/biblio.html')

os.chdir(DIR)
threading.Timer(0.9, open_browser).start()

print(f'Biblio lance  ->  http://localhost:{PORT}/biblio.html')
print(f'Donnees stockees dans  ->  {DATA}')
print('Ctrl+C pour arreter')

# Tente le port demandé, puis les suivants si occupé
for port in range(PORT, PORT + 10):
    try:
        with socketserver.TCPServer(('', port), Handler) as httpd:
            httpd.allow_reuse_address = True
            if port != PORT:
                print(f'(port {PORT} occupé, utilisation du port {port})')
                webbrowser.open(f'http://localhost:{port}/biblio.html')
            httpd.serve_forever()
        break
    except OSError:
        continue
else:
    print(f'Erreur : ports {PORT}-{PORT+9} tous occupés.')
