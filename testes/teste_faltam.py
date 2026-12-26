"""Sortear só os tons que faltam, usando a Evolução."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,locale='pt-BR',timezone_id='America/Bahia'); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.clock.install(time='2026-12-26T15:00:00-03:00')
    v=lambda x:pg.locator(x).is_visible(); T=lambda s:pg.clock.run_for(s*1000); tom=lambda:pg.inner_text('#tom')
    pg.goto(U); pg.click('#abertura'); assert not v('#grupo-quais')
    H={'2026-12-26':{**{f'acordes:tonal:maior|{n}':[2,300] for n in(0,7,2,9,4,5,10,3)},'acordes:tonal:maior|8':[1,40],'escalas:tonal:melodica|9':[1,100]},'2026-10-01':{'acordes:tonal:maior|1':[9,9000]}}
    pg.evaluate("d=>localStorage.setItem('sorteador_historico_v1',JSON.stringify({dias:d,nomes:{}}))",H); pg.goto(U); pg.click('#abertura')
    assert v('#grupo-quais') and '(4)' in pg.inner_text('#botaoFaltam') and pg.inner_text('#faltamDica').endswith('Db, F#, Ab, B'),pg.inner_text('#faltamDica'); pg.click('#botaoFaltam'); assert not v('#grupo-inicio'); pg.wait_for_timeout(50); pg.screenshot(path=R+'z1.png')
    ini=set(); 
    for m,st in(('quintas',7),('quartas',5),('cromaticoAsc',1),('cromaticoDesc',11),('random',0)):
        pg.click(f'[data-valor={m}]')
        for _ in range(6):
            pg.click('#novaOrdem' if v('#novaOrdem') else '#principal'); o=[tom()]; assert '1 de 4' in pg.inner_text('#posicao') and pg.locator('#progresso i').count()==4
            for i in range(3): pg.click('#principal'); o.append(tom())
            assert sorted(o)==['Ab','B','Db','F#'] and pg.inner_text('#principal')=='Sortear nova ordem'; ini.add(o[0])
            if st: P=dict(Ab=8,B=11,Db=1); P['F#']=6; k=[(P[x]-P[o[0]])*pow(st,-1,12)%12 for x in o]; assert k==sorted(k),(m,o)
            pg.click('#voltarOpcoes')
    assert len(ini)>=3
    # retomar um ciclo curto
    pg.click('[data-valor=quintas]'); pg.click('#principal'); pg.click('#principal'); t=tom(); pg.goto(U); pg.click('#abertura'); assert '2 de 4' in pg.inner_text('#retomarTexto') and 'Só os que faltam' in pg.inner_text('#retomarTexto'); pg.click('#retomarBotao'); assert tom()==t and '2 de 4' in pg.inner_text('#posicao')
    # estudar os que faltam ate acabar: conta cai e some
    pg.click('#voltarOpcoes'); pg.click('#novaOrdem'); [ (T(300), pg.click('#principal')) for _ in range(3)]; T(300); pg.click('#voltarOpcoes'); assert not v('#grupo-quais') and v('#grupo-inicio'),pg.inner_text('#botaoFaltam'); pg.click('#principal'); assert '4 de 4' in pg.inner_text('#posicao'); pg.click('#principal'); assert v('#opcoes') and pg.inner_text('#principal')=='Sortear'; pg.click('#principal'); assert '1 de 12' in pg.inner_text('#posicao'); pg.click('#voltarOpcoes')
    # pela evolucao, com transpositor
    pg.select_option('#instrumento','saxMib'); pg.click('[data-aba=evolucao]'); assert not v('#evEstudar'); pg.select_option('#evFiltro','escalas:tonal:melodica'); assert v('#evEstudar'); pg.click('#evEstudar'); assert v('#estudo') and '1 de 11' in pg.inner_text('#posicao') and pg.evaluate("escolha.forma+escolha.tipo+escolha.menor")=='escalasmenormelodica'; o=[tom()]
    for i in range(10): pg.click('#principal'); o.append(tom())
    assert len(set(o))==11 and 'F#m' not in o,o; pg.go_back(); pg.wait_for_timeout(100); assert v('#opcoes')
    for w in(320,390):
        pg.set_viewport_size(dict(width=w,height=844))
        for l in('en','es','de','fr','it','pt'):
            pg.click(f'#app [data-idioma={l}]'); x=pg.evaluate("[document.documentElement.scrollWidth,[...document.querySelectorAll('#grupo-quais button')].filter(b=>b.scrollWidth>b.clientWidth+1||b.offsetHeight>64).length]"); assert x==[w,0],(w,l,x)
            if w==390:
                pg.click('#abrirGuia')
                for i in range(4): assert pg.evaluate("document.querySelector('.guia-caixa').offsetHeight")<=844; pg.click('#guiaAvancar')
    assert not e,e; b.close()
