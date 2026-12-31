"""Dedo em qualquer partitura: soa a nota certa, com o nome; deslizar, rolar a página e tocar nas cifras."""
from comum import *

NOTAS = "[...document.querySelectorAll('#pauta .coluna')].map(c=>[...c.querySelectorAll('.nota')].map(g=>{let q=g.firstElementChild.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2,g.dataset.n]}))"
PC = lambda n: ({'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('#') - n[1:].count('b')) % 12
with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    def novo(w=390, h=844):
        cx = b.new_context(viewport=dict(width=w, height=h), locale='pt-BR', has_touch=True); pg = cx.new_page(); pg.on('pageerror', lambda x: e.append(str(x)))
        pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.wait_for_selector('#abertura', state='detached')
        pg.evaluate("window.tocou=[];{let f=notaSonora;notaSonora=function(c,s,m,...r){tocou.push(m);return f(c,s,m,...r)}};0"); return pg
    zera = lambda pg: pg.evaluate("document.getAnimations().forEach(a=>a.finish());parar();tocou.length=0;el('pauta').scrollIntoView({block:'center'})")
    pg = novo(); balao = lambda: pg.evaluate("el('balao').hidden?null:el('balao').textContent")
    MODOS = [dict(forma='acordes', familia='tonal', tipo='maior'), dict(forma='acordes', familia='tonal', tipo='menor', menor='melodica'), dict(forma='acordes', familia='barry', tipo='maior'), dict(forma='arpejos', familia='tonal', tipo='menor', menor='harmonica', grau=6),
             dict(forma='arpejos', familia='barry', tipo='menor', grau=1), dict(forma='escalas', familia='tonal', tipo='maior', grau=1), dict(forma='escalas', familia='messiaen', mess=3), dict(forma='escalas', familia='pentas', penta=6), dict(forma='progressoes', prog='251'), dict(forma='progressoes', prog='blues')]
    for m in MODOS:
        for instr in ('piano', 'saxMib', 'baixo'):
            pg.evaluate("([m,i])=>{Object.assign(escolha,{grau:0,alcance:'campo',quais:'todos'},m,{instrumento:i});aplicar();ordemAtual=listaAtual.slice();posicao=8;tela='estudo';mudarTela()}", [m, instr])
            zera(pg); som = pg.evaluate("somAtual"); cols = pg.evaluate(NOTAS); queda = pg.evaluate("INSTRUMENTOS[escolha.instrumento][1]"); assert len(cols) == len(som), (m, instr)
            alvo = [(i, k) for i, c in enumerate(cols) for k in range(len(c))]; alvo = alvo[::max(1, len(alvo)//9)]
            for i, k in alvo:
                x, y, nome = cols[i][k]; pg.evaluate("tocou.length=0"); pg.mouse.click(x+2, y+1); pg.wait_for_timeout(90)
                t = pg.evaluate("tocou"); certo = som[i][len(som[i])-len(cols[i])+k]
                assert t == [certo] and t[0] % 12 == (PC(nome)-queda) % 12 and balao() == nome, (m, instr, i, k, nome, t, certo, balao())
                assert pg.evaluate("document.querySelectorAll('#pauta .tocando').length") == 1
            # O rótulo embaixo de um acorde toca o acorde inteiro
            if len(cols[0]) > 1:
                pg.evaluate("tocou.length=0"); q = pg.locator('#pauta .coluna text').nth(1).bounding_box(); pg.mouse.click(q['x']+q['width']/2, q['y']+q['height']/2); pg.wait_for_timeout(90); assert pg.evaluate("tocou") == som[1], (m, instr)
    # Balão dentro da tela, some sozinho; deslizar pela escala soa todas, uma vez
    pg.evaluate("Object.assign(escolha,{forma:'escalas',familia:'tonal',tipo:'maior',grau:0,instrumento:'piano'});aplicar();mudarTela()"); zera(pg); cols = pg.evaluate(NOTAS)
    pg.mouse.move(cols[0][0][0], cols[0][0][1]); pg.mouse.down(); pg.mouse.move(cols[-1][0][0], cols[-1][0][1], steps=60)
    q = pg.locator('#balao').bounding_box(); assert q['x'] >= 0 and q['x']+q['width'] <= 390 and q['y']+q['height'] < cols[-1][0][1]-20; pg.wait_for_timeout(100); pg.screenshot(path=R+'toque.png')
    pg.mouse.up(); assert pg.evaluate("tocou") == [x[0] for x in pg.evaluate("somAtual")]; pg.wait_for_timeout(1500); assert balao() is None
    # Longe das notas (na clave), nada soa
    pg.evaluate("tocou.length=0"); q = pg.locator('#pauta').bounding_box(); pg.mouse.click(q['x']+6, q['y']+q['height']/2); pg.wait_for_timeout(80); assert pg.evaluate("tocou") == []
    # Cifras: na grade dos arpejos, no título e no rótulo
    pg.evaluate("escolher('grau',1)"); zera(pg); pg.click('#tituloPauta .tocavel'); pg.wait_for_timeout(90); assert len(pg.evaluate("tocou")) == 4 and pg.evaluate("document.querySelectorAll('#pauta .tocando').length") == 0
    pg.evaluate("Object.assign(escolha,{forma:'arpejos'});aplicar();mudarTela()"); zera(pg); pg.click('#campo button >> nth=4'); pg.wait_for_timeout(90); assert pg.evaluate("tocou") == [x[0] for x in pg.evaluate("somAtual")]
    zera(pg); pg.click('#tituloPauta .tocavel'); pg.wait_for_timeout(90); assert len(pg.evaluate("tocou")) == 4
    pg.evaluate("Object.assign(escolha,{forma:'acordes',alcance:'um'});aplicar();mudarTela()"); zera(pg); pg.click('#tom'); pg.wait_for_timeout(90); assert pg.evaluate("tocou") == pg.evaluate("somAtual[0]")

    # Dedo de verdade (toque): tela pequena, em que a página rola
    pg = novo(360, 480); balao = lambda: pg.evaluate("el('balao').hidden?null:el('balao').textContent"); c = pg.context.new_cdp_session(pg)
    pg.evaluate("Object.assign(escolha,{forma:'acordes'});aplicar();ordemAtual=listaAtual.slice();posicao=2;tela='estudo';mudarTela()"); zera(pg); cols = pg.evaluate(NOTAS); som = pg.evaluate("somAtual")
    def dedo(pontos, pausa=0, passo=16):
        T = lambda t, q: c.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=q))
        T('touchStart', [dict(x=pontos[0][0], y=pontos[0][1])]); pg.wait_for_timeout(pausa)
        for x, y in pontos[1:]: T('touchMove', [dict(x=x, y=y)]); pg.wait_for_timeout(passo)
        T('touchEnd', []); pg.wait_for_timeout(120)
    linha = lambda a, d, n: [(a[0]+(d[0]-a[0])*k/n, a[1]+(d[1]-a[1])*k/n) for k in range(n+1)]
    x, y, nome = cols[3][1]; rola = lambda: pg.evaluate("scrollY")
    dedo([(x, y)], 40); assert pg.evaluate("tocou") == [som[3][1]] and balao() == nome, 'toque rápido'
    zera(pg); s0 = rola(); dedo(linha((x, y), (x, y-150), 15)); assert pg.evaluate("tocou") == [] and rola() > s0+60, ('deslizar na vertical rola a página, sem som', pg.evaluate("tocou"), s0, rola())
    zera(pg); s0 = rola(); cols = pg.evaluate(NOTAS); a, d = cols[3][0], cols[3][-1]; dedo(linha(a[:2], d[:2], 20), 220); assert pg.evaluate("tocou") == som[3] and rola() == s0, ('segurar e deslizar passa pelas notas do acorde', pg.evaluate("tocou"), som[3], s0, rola())
    pg.evaluate("Object.assign(escolha,{forma:'escalas'});aplicar();mudarTela()"); zera(pg); s0 = rola(); cols = pg.evaluate(NOTAS); dedo(linha(cols[0][0][:2], cols[-1][0][:2], 60), 0, 10)
    assert pg.evaluate("tocou") == [x[0] for x in pg.evaluate("somAtual")] and rola() == s0, ('deslizar de lado toca a escala', pg.evaluate("tocou"), rola(), s0)
    assert not e, e; b.close()
