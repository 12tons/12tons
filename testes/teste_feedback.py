"""Envio de feedback, com o Google simulado."""
from urllib.parse import parse_qs
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(**{**p.devices['Pixel 7'],'viewport':dict(width=390,height=844)},locale='pt-BR',service_workers='block'); pg=cx.new_page(); e=[]; got=[]; modo=['ok']; pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
    def rota(r): 
        got.append((r.request.method,r.request.url,parse_qs(r.request.post_data or '')));
        r.fulfill(status=200,body='ok') if modo[0]=='ok' else r.abort()
    pg.route('**/docs.google.com/**',rota); pg.goto(U); pg.click('#abertura'); v=lambda x:pg.locator(x).is_visible(); W=lambda:pg.wait_for_timeout(300)
    pg.click('#feedback'); W(); pg.screenshot(path=R+'f1.png'); assert pg.input_value('#fbAparelho')=='Android'; pg.click('#fbEnviar'); assert 'Escreva' in pg.inner_text('#fbAviso') and not got
    pg.click('#fbTipos [data-tipo="1"]'); pg.fill('#fbDetalhes','Olá & "teste" + <b>ç</b>\nlinha 2'); pg.fill('#fbContato','a@b.com'); modo[0]='falha'; pg.click('#fbEnviar'); W(); assert 'Não foi possível' in pg.inner_text('#fbAviso') and v('#fbLink') and 'entry.1081180379=Ol' in pg.get_attribute('#fbLink','href') and pg.input_value('#fbDetalhes')!=''; pg.screenshot(path=R+'f2.png'); got.clear(); modo[0]='ok'
    pg.click('#fbEnviar'); W(); assert v('#fbAviso') and 'Enviado' in pg.inner_text('#fbAviso') and not v('#fbCampos'); pg.screenshot(path=R+'f3.png'); m,u,d=got[0]; print(m,u[-14:],d); assert len(got)==1 and d['entry.1039876925']==['Sugestão'] and d['entry.1081180379'][0].replace('\r','')=='Olá & "teste" + <b>ç</b>\nlinha 2' and d['entry.748012054']==['pt'] and d['entry.1326625866'][0].startswith('Android (Chrome')
    pg.click('#fbFechar'); pg.click('#feedback'); assert v('#fbCampos') and pg.input_value('#fbDetalhes')==''; pg.click('#fbFechar')
    pg.click('#app [data-idioma=de]'); pg.click('#feedback'); pg.fill('#fbDetalhes','Hallo'); got.clear(); pg.click('#fbEnviar'); W(); assert got[0][2]['entry.1039876925']==['Sugestão'] and got[0][2]['entry.748012054']==['de']; pg.click('#fbFechar')
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h))
        for l in('en','es','de','fr','it','pt'):
            pg.click(f'#app [data-idioma={l}]'); pg.click('#feedback'); x=pg.evaluate("[document.documentElement.scrollWidth,el('fb').offsetHeight,[...document.querySelectorAll('#fb button')].filter(b=>b.scrollWidth>b.clientWidth+1).length]"); assert x[0]==w and x[1]<=h and x[2]==0,(w,l,x); assert 'undefined' not in pg.inner_text('#fb'); pg.click('#fbFechar')
    assert not e,e; b.close()
