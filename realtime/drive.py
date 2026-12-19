import base64,time,sys,os
from shot import *
def run(frames,outdir,W=1920,H=1080,quiet=False):
    s=serve();os.makedirs(outdir,exist_ok=True)
    with sync_playwright() as p:
        b=launch(p);pg=b.new_page(viewport={'width':W,'height':H})
        pg.on('pageerror',lambda e:print('ERR',e))
        pg.on('console',lambda m:print('JS:',m.text) if ('rror' in m.text and 'Driver' not in m.text) else None)
        pg.add_init_script(f"window.W={W};window.H={H};")
        pg.goto('http://127.0.0.1:8791/index.html');pg.wait_for_function('window.ready===true',timeout=240000)
        for f in frames:
            t=time.time();d=pg.evaluate(f"frame({f})")
            open(f"{outdir}/f_{f:04d}.jpg",'wb').write(base64.b64decode(d.split(',')[1]))
            if not quiet:print(f,round(time.time()-t,2),flush=True)
        b.close()
if __name__=='__main__':
    run([int(x) for x in sys.argv[2:]],sys.argv[1])
