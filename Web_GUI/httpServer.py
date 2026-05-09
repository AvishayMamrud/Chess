import traceback
from SimpleHTTPServer import SimpleHTTPRequestHandler
import SocketServer
import json
from utils.constants import *
from utils.json_protocol import JsonProtocol
import mimetypes
import os
from functools import partial

PORT = 8000
HOST = "127.0.0.1"
WEB_ROOT = os.path.abspath(".")

class APIHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    protocol = JsonProtocol()
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        SimpleHTTPRequestHandler.end_headers(self)
    
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        SimpleHTTPRequestHandler.end_headers(self)
    
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.path = '/Web_GUI/index.html'
        elif not self.path.startswith('/api'):
            self.path = '/Web_GUI' + self.path
        file_path = self.path.lstrip('/')
        if not os.path.exists(file_path):
            self.send_error(404, "File not found")
            return
        mimetype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        try:
            with open(file_path, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mimetype)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except IOError:
            self.send_error(500, "Could not find file")

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(content_length)
        try:
            resp = APIHandler.protocol.handle_incoming(raw.decode('utf-8'))
            body = json.dumps(resp).encode('utf-8')
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        except Exception as e:
            self.send_response(400) 
            self.end_headers()
            payload={"error":"invalid json", "detail": str(e)} 
            print("[ERROR]: ", payload)
            traceback.print_exc()
            self.wfile.write(json.dumps(payload).encode('utf-8'))
            return
        
def run_chess_in_browser():
    SocketServer.TCPServer.allow_reuse_address = True
    httpd = SocketServer.ThreadingTCPServer((HOST, PORT), APIHandler) 
    print("Serving HTTP on %s:%s" % (HOST, PORT))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down")
        httpd.shutdown()