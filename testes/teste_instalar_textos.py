"""Instruções de instalação de cada navegador."""
from comum import *
S='AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 '; C='AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 '; M='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '; G='Gecko/20100101 Firefox/145.0'
NAVEGADORES=[('mac safari',M+S+'Safari/605.1.15','mac'),('mac chrome',M+C+'Safari/537.36','chromium'),('win edge','Mozilla/5.0 (Windows NT 10.0; Win64; x64) '+C+'Safari/537.36 Edg/140.0','chromium'),('linux chrome','Mozilla/5.0 (X11; Linux x86_64) '+C+'Safari/537.36','chromium'),('win firefox','Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:145.0) '+G,'firefoxWin'),('mac firefox','Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:145.0) '+G,'firefoxOutros'),('linux firefox','Mozilla/5.0 (X11; Linux x86_64; rv:145.0) '+G,'firefoxOutros'),('android chrome','Mozilla/5.0 (Linux; Android 14) '+C+'Mobile Safari/537.36','generico'),('android firefox','Mozilla/5.0 (Android 14; Mobile; rv:145.0) Gecko/145.0 Firefox/145.0','generico'),('iphone','Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) '+S+'Mobile/15E148 Safari/604.1','ios')]
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    for n,u,want in NAVEGADORES:
        cx=b.new_context(user_agent=u,locale='pt-BR',viewport=dict(width=700,height=800)); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
        pg.goto(U); pg.click('#abertura'); pg.click('#guiaPular')
        for l in('en','es','de','fr','it','pt'):
            pg.click(f'#app [data-idioma={l}]'); pg.click('#instalar'); t=pg.inner_text('#ajudaTexto'); assert '{' not in t and 'undefined' not in t
            exp=pg.evaluate("c=>{let d=document.createElement('p');d.innerHTML=TEXTOS[idioma][c].split('{')[0];return d.textContent}",want); assert pg.evaluate("el('ajudaTexto').textContent").startswith(exp),(n,l)
            vis=pg.locator('#copiarLink').is_visible(); assert vis==(want=='firefoxOutros')
            if vis and l=='pt':
                pg.screenshot(path=R+n[:3]+'fx.png'); pg.click('#copiarLink'); pg.wait_for_timeout(200); assert pg.inner_text('#copiarLink')=='Link copiado'
                pg.evaluate("()=>{let t=document.createElement('textarea');t.id='zz';el('ajuda').append(t);t.focus()}"); pg.keyboard.press('Control+V'); assert pg.input_value('#zz').startswith('http')
            pg.click('#ajuda form button')
        assert not e,(n,e); cx.close()
    b.close()
