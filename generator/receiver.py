# Tiny local receiver: browser pages POST JSON here, appended to data/inbox.jsonl
import http.server, json, os, sys
OUT = sys.argv[1]
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); body = self.rfile.read(n).decode('utf-8', 'replace')
        with open(OUT, 'a') as f: f.write(body.replace('\n', ' ') + '\n')
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'ok')
    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        q = parse_qs(urlparse(self.path).query)
        if 'd' in q:
            with open(OUT, 'a') as f: f.write(q['d'][0].replace('\n', ' ') + '\n')
        nxt = q.get('next', [''])[0]
        self.send_response(200); self._cors(); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers()
        self.wfile.write(('<html><body>saved' + (f'<script>location.href={json.dumps(nxt)}</script>' if nxt else '') + '</body></html>').encode())
    def log_message(self, *a): pass
http.server.HTTPServer(('127.0.0.1', 8765), H).serve_forever()
