"""Deterministic WebGL render. Run with Python 3, Playwright, Chrome and FFmpeg."""
import base64, functools, http.server, threading, sys, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
frames = root / 'frames_dawn'
frames.mkdir(exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def render(numbers):
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root))) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        b=p.chromium.launch(channel='chrome',args=['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11'])
        pg=b.new_page(viewport=dict(width=1920,height=1080))
        pg.on('pageerror',lambda e: print(e,flush=True))
        pg.on('console',lambda m: print(m.text[:500],flush=True) if m.type=='error' else None)
        pg.goto(f'http://127.0.0.1:{server.server_port}/dawn.html')
        pg.wait_for_function('!!window.drawFrame',timeout=15000)
        print(pg.evaluate('window.gpu'),flush=True)
        start=time.time()
        for k,n in enumerate(numbers):
            data=pg.evaluate('n=>window.drawFrame(n)',n)
            (frames/f'{n:04}.jpg').write_bytes(base64.b64decode(data.split(',')[1]))
            if k%48==0: print(n,round(time.time()-start,1),flush=True)
        b.close()
        server.shutdown()

if __name__=='__main__':
    if sys.argv[1:]:
        render(map(int,sys.argv[1:]))
    else:
        render(range(720))
        subprocess.run([sys.executable,root/'score.py'],check=True)
        subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',frames/'%04d.jpg','-i',frames/'dawn.wav',
            '-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fade=in:n=12,fade=out:s=690:n=29',
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-crf','16','-preset','fast',
            '-c:a','aac','-b:a','256k','-movflags','+faststart',root.parent/'videos/N700S_Dawn.mp4'],check=True)
