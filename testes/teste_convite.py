"""Convite para instalar no topo das opções."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    def novo(sa=False,**k):
        cx=b.new_context(locale='pt-BR',device_scale_factor=2,**{'viewport':dict(width=390,height=844),**k}); pg=cx.new_page(); pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1');"+("const o=matchMedia.bind(window);window.matchMedia=q=>/display-mode/.test(q)?{matches:true}:o(q)" if sa else "")); pg.goto(U); pg.click('#abertura'); return pg
    e=[]; pg=novo(); v=lambda x,q=None:(q or pg).locator(x).is_visible(); assert v('#convite') and v('#instalar'); pg.wait_for_timeout(200); pg.screenshot(path=R+'v1.png')
    pg.click('#conviteInstalar'); assert v('#ajuda'); pg.click('#ajuda form button')
    pg.evaluate("()=>{let x=new Event('beforeinstallprompt',{cancelable:true});x.prompt=()=>{window.n=1};dispatchEvent(x)}"); pg.click('#conviteInstalar'); assert pg.evaluate('n')==1 and not v('#ajuda')
    pg.click('#principal'); assert not v('#convite'); pg.click('#voltarOpcoes'); assert v('#convite'); pg.evaluate("window.scrollTo(0,9999)"); pg.wait_for_timeout(200); pg.screenshot(path=R+'v2.png')
    pg.click('#conviteFechar'); assert not v('#convite') and v('#instalar'); pg.reload(); pg.click('#abertura'); assert not v('#convite') and v('#instalar')
    q=novo(True); assert not v('#convite',q) and not v('#instalar',q); q=novo(); q.evaluate("dispatchEvent(new Event('appinstalled'))"); assert not v('#convite',q) and not v('#instalar',q)
    q=novo(viewport=dict(width=1280,height=800)); q.wait_for_timeout(200); q.screenshot(path=R+'v3.png')
    for w in(320,360,390):
        q=novo(viewport=dict(width=w,height=700))
        for l in('en','es','de','fr','it','pt'): q.click(f'#app [data-idioma={l}]'); x=q.evaluate("[document.documentElement.scrollWidth,el('convite').offsetHeight,el('conviteInstalar').scrollWidth>el('conviteInstalar').clientWidth]"); assert x[0]==w and x[1]<130 and not x[2],(w,l,x)
    assert not e,e; b.close()
