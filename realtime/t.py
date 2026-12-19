from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(); pg.set_content("<canvas id=c></canvas>")
    print(pg.evaluate("(()=>{const g=document.getElementById('c').getContext('webgl2');return g? g.getParameter(g.VERSION):'none'})()"))
    b.close()
