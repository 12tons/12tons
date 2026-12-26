"""Imagem para compartilhar e cópia de segurança."""
import json
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); e=[]
    def novo():
        cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,locale='pt-BR',timezone_id='America/Bahia',accept_downloads=True); pg=cx.new_page(); pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.clock.install(time='2026-12-26T15:00:00-03:00'); pg.goto(U); pg.click('#abertura'); return pg
    pg=novo(); T=lambda s:pg.clock.run_for(s*1000); H=lambda q=None:(q or pg).evaluate("lerHistorico()"); v=lambda x:pg.locator(x).is_visible()
    pg.click('[data-valor=escalas]'); pg.click('[data-valor=menor]'); pg.click('[data-valor=melodica]'); pg.click('[data-valor=escolhido]'); pg.click("[data-tom='9']"); pg.click('#principal'); pg.click('[data-grau="0"]'); T(6); pg.click('[data-grau="3"]'); T(100); pg.click('[data-grau="6"]'); T(30); pg.click('#voltarOpcoes'); d=H()['dias']['2026-12-26']['escalas:tonal:melodica|9']; print(d); assert d[0]==1 and 134<=d[1]<=137 and abs(sum(d[2].values())-d[1])<=2 and d[2]['3'] in range(99,102)
    pg.click('[data-valor=arpejos]'); pg.click('[data-valor=triade]'); pg.click('#principal'); T(25); pg.click('#voltarOpcoes'); assert list(H()['dias']['2026-12-26']['arpejos:tonal:melodica|9'][2])==['6t'],H()
    pg.click('[data-valor=escalas]'); pg.click('[data-valor=minhas]'); pg.click('#principal'); pg.fill('#edNome','Série X'); pg.click('[data-tipo=serie]'); [pg.click(f'#edNotas [data-n="{n}"]') for n in(2,5,1)]; pg.click('#edSalvar'); pg.click('#principal'); T(40); pg.click('#voltarOpcoes')
    pg.click('[data-aba=evolucao]'); assert v('#evDica') and not v('#evDetalhe'); pg.select_option('#evFiltro','escalas:tonal:melodica'); assert v('#evGraus') and 'Lídio ♭7' in pg.inner_text('#evGraus') and 'Alterado' in pg.inner_text('#evGraus') and pg.locator('#evGraus .zero').count()==4; pg.locator('#evDetalhe').scroll_into_view_if_needed(); pg.screenshot(path=R+'x1.png')
    pg.select_option('#evFiltro','arpejos:tonal:melodica'); assert 'Tríades' in pg.inner_text('#evTipos'); pg.select_option('#evFiltro','escalas:tonal:melodica')
    pg.click('#evCompartilhar'); pg.fill('#evNome','Aluno Exemplo'); pg.wait_for_timeout(100); T(1); pg.wait_for_function("el('evImagem').naturalWidth>0"); assert v('#evImagem'); pg.screenshot(path=R+'x2.png')
    with pg.expect_download() as dl: pg.click('#evBaixar')
    dl.value.save_as(R+'evolucao.png'); assert dl.value.suggested_filename=='sortom-evolucao.png'; pg.click('#evEnvio form button')
    with pg.expect_download() as dl: pg.click('#evSalvar')
    dl.value.save_as(R+'copia.json'); print(dl.value.suggested_filename)
    q=novo(); q.click('[data-aba=evolucao]'); q.set_input_files('#evArquivo',R+'copia.json'); q.wait_for_timeout(300); assert 'restaurada' in q.inner_text('#evAviso') and H(q)['dias'].keys()==H()['dias'].keys() and {k:x[1] for k,x in H(q)['dias']['2026-12-26'].items()}=={k:x[1] for k,x in H()['dias']['2026-12-26'].items()} and q.evaluate('colecoes.length')==1; a=H(q); q.set_input_files('#evArquivo',R+'copia.json'); q.wait_for_timeout(200); assert H(q)==a and q.evaluate('colecoes.length')==1
    ruim=json.load(open(R+'copia.json')); ruim['historico']['dias']={'x':{},'2026-01-01':{'escalas:tonal:zzz|1':[1,99],'acordes:tonal:maior|3':[2,'a'],'acordes:tonal:maior|44':[1,9],'<img>|1':[1,9]}}; json.dump(ruim,open(R+'ruim.json','w')); q.set_input_files('#evArquivo',R+'ruim.json'); q.wait_for_timeout(200); q.click('[data-dias="0"]'); assert 'undefined' not in q.inner_text('body') and 'NaN' not in q.inner_text('body'); open(R+'lixo.json','w').write('oi'); q.set_input_files('#evArquivo',R+'lixo.json'); q.wait_for_timeout(200); assert 'não é uma cópia' in q.inner_text('#evAviso')
    assert not e,e; b.close()
