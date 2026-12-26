"""Botão de instalar quando o navegador oferece a instalação."""
from comum import *
A='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(user_agent=A,locale='pt-BR',viewport=dict(width=390,height=844)); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura')
    ev="()=>{let e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{window.n=(window.n||0)+1};dispatchEvent(e)}"
    pg.click('#instalar'); assert 'meio minuto' in pg.inner_text('#ajuda') and not pg.locator('#instalarAgora').is_visible()
    pg.evaluate(ev); assert pg.locator('#instalarAgora').is_visible(); pg.click('#instalarAgora'); assert pg.evaluate('n')==1 and not pg.locator('#ajuda').is_visible()
    pg.click('#instalar'); assert not pg.locator('#instalarAgora').is_visible(); pg.click('#ajuda form button'); pg.evaluate(ev); pg.click('#instalar'); assert pg.evaluate('n')==2 and not pg.locator('#ajuda').is_visible(); assert not e,e; b.close()
