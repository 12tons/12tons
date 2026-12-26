"""O que conta como estudo e o que a aba Evolução mostra."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,locale='pt-BR',timezone_id='America/Bahia'); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
    pg.clock.install(time='2026-12-26T22:00:00-03:00'); pg.goto(U); pg.click('#abertura'); H=lambda:pg.evaluate("lerHistorico().dias"); T=lambda s:pg.clock.run_for(s*1000); v=lambda x:pg.locator(x).is_visible()
    pg.click('[data-aba=evolucao]'); assert v('#evVazio') and not v('#evDados') and not v('#principal') and not v('#opcoes'); pg.go_back(); assert v('#opcoes') and v('#principal')
    pg.click('[data-valor=escolhido]'); pg.click('#principal'); T(5); pg.click('#principal'); assert H()=={} ; T(40); pg.click('#principal'); h=H()['2026-12-26']; assert list(h)==['acordes:tonal:maior|7'] and h['acordes:tonal:maior|7'][0]==1 and h['acordes:tonal:maior|7'][1] in(40,41) and h['acordes:tonal:maior|7'][2]['q'] in(40,41),h
    T(12); pg.click('#voltarOpcoes'); T(300); assert H()['2026-12-26']['acordes:tonal:maior|2'][:2]==[1,12]; pg.click('#principal'); T(20); assert H()['2026-12-26']['acordes:tonal:maior|2'][1] in range(20,34),H(); T(3000); d=H(); assert max(x[1] for x in d['2026-12-26'].values())<=612 and sum(x[1] for x in d['2026-12-26'].values())<=40+12+612,d
    # dispositivo dormindo e aba escondida
    pg.click('#principal'); T(15); pg.clock.fast_forward(3600*1000); T(1); x=H(); k=[z for z in x['2026-12-26'] if z.endswith('|9')][0]; assert x['2026-12-26'][k][1]<60,x
    pg.evaluate("Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); a=H(); T(200); assert H()==a; pg.evaluate("Object.defineProperty(document,'hidden',{get:()=>false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); T(20); assert H()!=a; assert not e,e
    pg.click('#voltarOpcoes'); pg.clock.set_fixed_time('2026-12-26T23:00:00-03:00')
    # relatorio
    dias={'2026-12-26':{'acordes:tonal:maior|0':[6,1900],'acordes:tonal:maior|7':[5,900],'escalas:tonal:melodica|9':[3,700],'escalas:tonal:melodica|4':[1,200],'acordes:tonal:maior|5':[3,500],'escalas:minhas:cx|0':[1,90]},'2026-12-10':{'arpejos:barry:menor|2':[2,400],'escalas:messiaen:2|3':[1,30],'acordes:tonal:maior|2':[2,450]},'2026-09-01':{'escalas:pentas:1|10':[9,5000]}}
    pg.evaluate("d=>localStorage.setItem('sorteador_historico_v1',JSON.stringify({dias:d,nomes:{cx:'Minha <b>série</b>'}}))",dias); pg.goto(U); pg.click('#abertura'); pg.click('[data-aba=evolucao]'); pg.wait_for_timeout(100); assert v('#evDados'); r=pg.inner_text('#evResumo').split('\n'); print(r); assert r[0]=='1 h 26 min' and r[2]=='2' and r[4]=='7/12'
    pg.screenshot(path=R+'w1.png',full_page=True); pg.click('[data-dias="7"]'); assert pg.inner_text('#evResumo').split('\n')[2]=='1'; pg.click('[data-dias="0"]'); assert '3' in pg.inner_text('#evResumo').split('\n')[2]; pg.select_option('#evFiltro','escalas:tonal:melodica'); assert pg.locator('#evTons li').count()==12 and 'Am' in pg.inner_text('#evMais') and pg.locator('#evTons .zero').count()==10; pg.screenshot(path=R+'w2.png',full_page=True)
    pg.click('[data-aba=opcoes]'); pg.wait_for_timeout(100); pg.select_option('#instrumento','saxMib'); pg.click('[data-aba=evolucao]'); assert 'F#m' in pg.inner_text('#evMais'),pg.inner_text('#evMais'); pg.click('#evApagar'); assert H()!={}; pg.click('#evApagar'); assert H()=={} and v('#evVazio')
    pg.evaluate("d=>localStorage.setItem('sorteador_historico_v1',JSON.stringify({dias:d}))",dias)
    for w in(320,390):
        pg.set_viewport_size(dict(width=w,height=800))
        for l in('en','es','de','fr','it','pt'): pg.click(f'#app [data-idioma={l}]'); assert pg.evaluate("document.documentElement.scrollWidth")==w,(w,l); assert 'undefined' not in pg.inner_text('body'); bad=pg.evaluate("[...document.querySelectorAll('#abas button,#evPeriodo button,.barras small,#evResumo b')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.innerText)"); assert not bad,(w,l,bad)
    assert not e,e; b.close()
