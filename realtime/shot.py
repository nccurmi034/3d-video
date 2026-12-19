import sys, json, base64, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
socketserver.TCPServer.allow_reuse_address=True
def serve():
    h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/web')
    class Q(h.func):
        def log_message(self,*a): pass
    s=socketserver.TCPServer(('127.0.0.1',8791),functools.partial(Q,directory='/home/claude/web'));s.allow_reuse_address=True
    threading.Thread(target=s.serve_forever,daemon=True).start();return s
def launch(p):
    return p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files'])
