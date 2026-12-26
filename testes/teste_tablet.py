"""Tablet: estudo maior; deitado, partitura ao lado e inteira acima do botão. No celular, nada muda."""
from comum import *

CASOS = ["{forma:'progressoes',prog:'blues'}", "{forma:'progressoes',prog:'251m',alvo:'m7M'}", "{forma:'acordes',familia:'tonal',tipo:'menor',menor:'melodica'}", "{forma:'acordes',familia:'barry',tipo:'maior'}",
         "{forma:'escalas',familia:'tonal',tipo:'maior'}", "{forma:'escalas',familia:'messiaen',mess:7}", "{forma:'arpejos',familia:'tonal',tipo:'maior'}"]
MEDE = """()=>{let q=x=>el(x).getBoundingClientRect(),p=q('pauta'),c=q('campo'),b=q('principal');
  return {larg:document.documentElement.scrollWidth-innerWidth,livre:b.top-p.bottom,lado:p.left>=c.right-1,topo:p.top,tom:parseFloat(getComputedStyle(el('tom')).fontSize),app:q('app').width,
    corta:[...document.querySelectorAll('#campo span,#campo button,#estudo button,#principal')].filter(x=>x.offsetParent&&x.scrollWidth>x.clientWidth+1).length}}"""
with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    for nome, w, h in (('pe', 820, 1106), ('pe', 768, 954), ('pe', 1024, 1292), ('deitado', 1180, 746), ('deitado', 1024, 694), ('deitado', 1366, 950), ('celular', 390, 844), ('celular', 844, 390), ('celular', 915, 412)):
        pg = b.new_page(viewport=dict(width=w, height=h), locale='pt-BR'); pg.on('pageerror', lambda x: e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura')
        assert pg.evaluate("el('app').getBoundingClientRect().width") <= 480   # as opções continuam na coluna de sempre
        for caso in CASOS:
            for ins in ('piano', 'cello', 'saxMib'):
                for k in (0, 6):
                    pg.evaluate("([k,i])=>{Object.assign(escolha,%s,{instrumento:i});aplicar();ordemAtual=listaAtual.slice();posicao=k;tela='estudo';desenhar();scrollTo(0,0)}" % caso, [k, ins]); m = pg.evaluate(MEDE); onde = (nome, w, h, caso, ins, k, m)
                    assert m['larg'] <= 0 and not m['corta'], onde
                    if nome == 'celular': assert m['tom'] == 4.6*16 and m['app'] <= 480 and not m['lado'], onde
                    if nome == 'pe': assert m['tom'] > 110 and not m['lado'], onde
                    if nome == 'deitado': assert m['lado'] and m['livre'] >= 0, onde
                    if (w, h) == (820, 1106) and 'barry' not in caso: assert m['livre'] >= 0, onde
        pg.click('#voltarOpcoes'); assert pg.evaluate("el('app').className.includes('estudando')") is False and pg.evaluate("el('app').getBoundingClientRect().width") <= 480; pg.close()
    assert not e, e; b.close()
