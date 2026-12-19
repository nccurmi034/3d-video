import base64,time,sys
from shot import *
s=serve()
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':1280,'height':720})
    pg.on('console',lambda m:print('JS:',m.text)); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://127.0.0.1:8765/index.html');pg.wait_for_function('window.ready===true',timeout=60000)
    t=time.time()
    pg.evaluate("test({x:-60,y:6,z:30,lx:-40,ly:2,lz:0,fov:35,tx:0})")
    pg.screenshot(path='/tmp/t1.png');print('t',time.time()-t)
    pg.evaluate("test({x:25,y:2.5,z:12,lx:0,ly:1.8,lz:0,fov:40,tx:0})");pg.screenshot(path='/tmp/t2.png')
    b.close()
