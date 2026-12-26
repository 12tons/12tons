"""Sessão interrompida: aparece, retoma no mesmo ponto e some quando deve."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,locale='pt-BR'); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); 
    v=lambda x:pg.locator(x).is_visible(); re=lambda:(pg.goto(U),pg.click('#abertura')); W=lambda:pg.wait_for_timeout(200)
    re(); assert not v('#retomar'); pg.click('[data-valor=escalas]'); pg.click('[data-valor=menor]'); pg.click('[data-valor=melodica]'); pg.click('#principal'); [pg.click('#principal') for _ in range(4)]; pg.click('[data-grau="3"]'); t=pg.inner_text('#tom')
    re(); W(); assert v('#opcoes') and v('#retomar') and not v('#estudo') and pg.inner_text('#retomarTom')==t and '5 de 12' in pg.inner_text('#retomarTexto') and 'Melódica' in pg.inner_text('#retomarTexto') and pg.inner_text('#principal')=='Sortear'; pg.screenshot(path=R+'r.png')
    # mexer nas opcoes nao perde; instrumento atual vale; idioma atualiza
    pg.click('[data-valor=maior]'); pg.click('[data-valor=acordes]'); assert v('#retomar') and pg.inner_text('#retomarTom')==t; re(); assert v('#retomar') and pg.inner_text('#retomarTom')==t and pg.evaluate("escolha.tipo+escolha.forma")=='maioracordes'
    pg.click('#app [data-idioma=en]'); assert '5 of 12' in pg.inner_text('#retomarTexto') and 'Melodic' in pg.inner_text('#retomarTexto'); pg.click('#app [data-idioma=pt]'); pg.select_option('#instrumento','saxMib'); assert pg.inner_text('#retomarTom')!=t; pg.select_option('#instrumento','piano')
    pg.click('#retomarBotao'); W(); assert pg.inner_text('#tom')==t and pg.get_attribute('[data-grau="3"]','aria-pressed')=='true' and '5 de 12' in pg.inner_text('#posicao'); pg.go_back(); W(); assert v('#opcoes') and pg.inner_text('#principal')=='Continuar' and not v('#retomar')
    pg.click('#principal'); re(); pg.click('#principal'); W(); assert '1 de 12' in pg.inner_text('#posicao'); re(); assert '1 de 12' in pg.inner_text('#retomarTexto'); pg.click('#retomarFechar'); assert not v('#retomar'); re(); assert not v('#retomar')
    pg.click('#principal'); [pg.click('#principal') for _ in range(11)]; assert '12 de 12' in pg.inner_text('#posicao'); re(); assert not v('#retomar') and v('#opcoes')
    # colecao apagada
    pg.click('[data-valor=escalas]'); pg.click('[data-valor=minhas]'); pg.click('#principal'); pg.click('#edNotas [data-n="7"]'); pg.click('#edSalvar'); pg.click('#principal'); re(); assert v('#retomar'); pg.evaluate("localStorage.setItem('sorteador_colecoes_v1','[]')"); re(); assert not v('#retomar')
    assert not e,e
    pg.evaluate("localStorage.setItem('sorteador_estado_v1',JSON.stringify({escolha:{forma:'acordes',acorde:'tetrade',tipo:'maior',modo:'quintas',inicio:'sorteado'},ordem:['D','A','E','B','F#','Db','Ab','Eb','Bb','F','C','G'],posicao:2}))")
    for w in(320,360,390):
        pg.set_viewport_size(dict(width=w,height=700)); re()
        for l in('en','es','de','fr','it','pt'): pg.click(f'#app [data-idioma={l}]'); x=pg.evaluate("[document.documentElement.scrollWidth,el('retomar').offsetHeight]"); assert x[0]==w and x[1]<150,(w,l,x)
    print('larguras ok'); b.close()
