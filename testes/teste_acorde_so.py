"""Um acorde só, nos 12 tons: editor (tipo, extensões, baixo), cifra, notas, grafia, partitura, som, histórico e retomada."""
import random
from comum import *

# Teoria escrita de novo aqui, sem olhar para o app
TIPO = [{0: 0, 2: 4, 4: 7}, {0: 0, 2: 3, 4: 7}, {0: 0, 1: 2, 4: 7}, {0: 0, 3: 5, 4: 7}, {0: 0, 4: 7}, {0: 0, 2: 4, 4: 8}, {0: 0, 2: 3, 4: 6}]
EXT = ['b5', '#5', '6', '7', '7M', 'b9', '9', '#9', '11', '#11', 'b13', '13']
TENS = {'b9': (1, 1), '9': (1, 2), '#9': (1, 3), '11': (3, 5), '#11': (3, 6), 'b13': (5, 8), '13': (5, 9)}
LET = 'CDEFGAB'; SEMI = dict(zip(LET, (0, 2, 4, 5, 7, 9, 11)))
pc = lambda n: (SEMI[n[0]] + n.count('#') - n[1:].count('b')) % 12

def esperado(t, exts, baixo):
    """Semitons que precisam soar, e a letra de cada nota do tipo e da sétima"""
    d = dict(TIPO[t]); certo = {}
    if 'b5' in exts: d[4] = 6
    if '#5' in exts: d[4] = 8
    for l, n in d.items(): certo[n] = l
    if '6' in exts: certo[9] = 5
    if '7' in exts: certo[9 if t == 6 else 10] = 6
    if '7M' in exts: certo[11] = 6
    tens = {TENS[x][1]: TENS[x][0] for x in exts if x in TENS}
    soam = set(certo) | set(tens)
    if tens and {'6', '7', '7M'} & set(exts) and d.get(4) == 7 and baixo != 7: soam.discard(7)
    return soam | {max(baixo, 0)}, certo, tens

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    cx = b.new_context(viewport=dict(width=390, height=844), locale='pt-BR'); pg = cx.new_page(); pg.on('pageerror', lambda x: e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.wait_for_selector('#abertura', state='detached')

    # Todos os acordes possíveis, em C; e uma amostra deles nos outros tons
    todos = pg.evaluate("""()=>{let o=[];for(let t=0;t<7;t++)for(let e=0;e<4096;e++)if(lerUm(t+'z'+e.toString(36)))o.push([t,e]);return o}""")
    assert len(todos) > 1000, len(todos)
    nomes = lambda m: [x for i, x in enumerate(EXT) if m >> i & 1]
    for t, m in todos: assert not any(set(par) <= set(nomes(m)) for par in (('7','7M'),('6','7'),('b5','#5'),('9','b9'),('9','#9'),('11','#11'),('b13','13'),('6','13'))), (t, nomes(m))
    random.seed(4); casos = [(t, m, -1, 'C') for t, m in todos]
    maiores = ['C','G','D','A','E','B','F#','Db','Ab','Eb','Bb','F']; menores = ['C','G','D','A','E','B','F#','C#','G#','Eb','Bb','F']
    for _ in range(9000):
        t, m = random.choice(todos); casos.append((t, m, random.randint(-1, 11), random.choice(menores if t in (1, 6) else maiores)))
    casos = [c for c in casos if c[2] != 0]
    H = '0123456789abcdefghijklmnopqrstuvwxyz'
    def b36(n): return (b36(n // 36) if n > 35 else '') + H[n % 36]
    saida = pg.evaluate("l=>l.map(([r,c])=>{let a=acordeUm(r,c);return [a.cifra,a.notas,a.graus]})", [[r, f"{t}{'z' if bx < 0 else H[bx]}{b36(m)}"] for t, m, bx, r in casos])
    cifras = {}
    for (t, m, bx, r), (cifra, notas, graus) in zip(casos, saida):
        q = (r, t, nomes(m), bx, cifra, notas); soam, certo, tens = esperado(t, nomes(m), bx)
        rel = [(pc(n) - pc(r)) % 12 for n in notas]
        assert set(rel) == soam and len(set(rel)) == len(rel), q            # nem falta, nem sobra, nem dobra
        assert rel[0] == max(bx, 0) and len(graus) == len(notas), q          # o baixo pedido é a nota mais grave
        assert all(len(n) < 4 for n in notas), q
        for n, k in list(zip(notas, rel))[1:]:
            l = (LET.index(n[0]) - LET.index(r[0])) % 7
            if k in certo and k not in tens and not (t == 6 and k == 9): assert l == certo[k], q   # a letra segue o grau
            if k in tens and k not in certo: assert l == tens[k] or len(LET) and abs(l - tens[k]) in (1, 6), q
        assert ('/' in cifra) == (bx > 0) and (bx < 0 or cifra.endswith('/' + notas[0])), q
        if r == 'C' and bx < 0: assert cifras.setdefault(cifra, notas) == notas, ('mesma cifra, notas diferentes', q, cifras[cifra])
    C = lambda cod: pg.evaluate("c=>{let a=acordeUm('C',c);return a.cifra+': '+a.notas.join(' ')}", cod)
    cod = lambda t, *x, bx='z': f"{t}{bx}{b36(sum(1 << EXT.index(k) for k in x))}"
    for c, certo in ((cod(0,'7','#11',bx='7'), 'C7(#11)/G: G E Bb C F#'), (cod(0,'7'), 'C7: C E G Bb'), (cod(1,'7M'), 'Cm(7M): C Eb G B'), (cod(1,'7','b5'), 'Cø: C Eb Gb Bb'), (cod(6,'7'), 'C°7: C Eb Gb A'),
                     (cod(0,'7M','9'), 'C7M(9): C E B D'), (cod(3,'7'), 'C7sus4: C F G Bb'), (cod(0,'6','9'), 'C6(9): C E A D'), (cod(0,'7',bx='4'), 'C7/E: E G Bb C'), (cod(0,bx='2'), 'C/D: D C E G'), (cod(0,'7','b9','13'), 'C7(b9,13): C E Bb Db A'),
                     (cod(5,'7'), 'C7(#5): C E G# Bb'), (cod(4), 'C5: C G'), (cod(0,'7M','6'), 'C7M(6): C E G A B')): assert C(c) == certo, (C(c), certo)

    assert pg.evaluate("c=>umAssunto(c)", cod(0,'#5','7')) == cod(5,'7')

    # Editor: ligar uma extensão desliga a que contradiz; trocar o tipo tira o que não cabe
    X = lambda n: f"#umExts [data-ext='{EXT.index(n)}']"; cif = lambda: pg.inner_text('#umCifra')
    assert not pg.locator('#umCifra').is_visible(); pg.click('[data-grupo=alcance] [data-valor=um]'); assert cif() == 'C7' and not pg.locator('#grupo-familia').is_visible() and not pg.locator('#grupo-tipo').is_visible()
    pg.click(X('7M')); assert cif() == 'C7M'; pg.click(X('7')); assert cif() == 'C7'; pg.click(X('#11')); pg.select_option('#umBaixo', '7'); assert cif() == 'C7(#11)/G'
    pg.click("#umTipos [data-tipo='6']"); assert cif() == 'C°7/G'; pg.click("#umTipos [data-tipo='0']"); pg.click(X('#11')); assert cif() == 'C7(#11)/G' and 'C7(#11)/G' in pg.inner_text('#resumo') or pg.evaluate("el('resumo').textContent").count('C7(#11)/G')
    pg.click('#umOuvir'); pg.wait_for_timeout(200); assert pg.evaluate("!!tocando&&somAtual.length===1"); pg.click('#umOuvir'); assert not pg.evaluate("!!tocando")

    # Estudo: 12 tons, partitura igual à cifra, som igual à partitura
    le = r"""()=>{let v=[...document.querySelectorAll('#campo button')].map(x=>x.innerText.split('\n').pop());return [el('tom').textContent,v,somAtual,el('tom').scrollWidth<=el('tom').clientWidth,el('estudo').offsetHeight,document.querySelectorAll('#pauta .coluna').length,[...document.querySelectorAll('#pauta .coluna use')].map(x=>[x.getAttribute('href').slice(3),+x.getAttribute('y')])]}"""
    BASE = {'sol': 30, 'sol8': 30, 'fa': 18, 'do': 24}
    def confere(instr, clave):
        tom, notas, som, cabe, alt, col, usos = pg.evaluate(le); assert cabe and col == 1, (instr, tom)
        assert [pg.evaluate("n=>n", n) for n in notas] and tom.endswith('/' + notas[0]) or '/' not in tom
        cabecas = sorted((y for s, y in usos if s == 'semibreve'), reverse=True); base = pg.evaluate("CLAVES[INSTRUMENTOS[escolha.instrumento][0]][0]")
        assert [LET[int((40 - y) / 5 + base) % 7] for y in cabecas] == [n[0] for n in notas], (instr, tom, notas, cabecas)
        ac = {y: s for s, y in usos if s in ('s', 'b', 'x', 'bb')}
        for y, n in zip(cabecas, notas): assert ac.get(y) == {'': None, '#': 's', 'b': 'b', '##': 'x', 'bb': 'bb'}[n[1:]], (instr, tom, n, ac)
        assert min(cabecas) >= -40 and max(cabecas) <= 75, (instr, tom, cabecas)
        q = pg.evaluate("INSTRUMENTOS[escolha.instrumento][1]"); assert [x % 12 for x in som[0]] == [(pc(n) - q) % 12 for n in notas] and som[0] == sorted(som[0]) and [x[0] for x in som[1:]] == som[0], (instr, tom)
        return tom, alt
    pg.click('#principal'); vistos = []
    for k in range(12):
        vistos.append(confere('piano', 0)); pg.click('#principal') if k < 11 else None
    assert len({t for t, _ in vistos}) == 12 and len({a for _, a in vistos}) == 1, ('12 tons, sem a tela pular', vistos)
    pg.click('#campo button >> nth=1'); pg.wait_for_timeout(150); assert pg.evaluate("!!tocando"); pg.click('#escutar'); pg.wait_for_timeout(700); pg.screenshot(path=R+'acorde-so.png')
    # Tocar na partitura: soa a nota mais perto do dedo e aparece o nome dela; deslizar passa pelas outras
    pg.click('#anterior'); pg.wait_for_timeout(600); notas = pg.evaluate(le)[1]; assert pg.inner_text('#tituloPauta') == 'Toque nas notas da partitura'
    alt = pg.evaluate("el('estudo').offsetHeight")
    pg.evaluate("window.tocou=[];{let f=notaSonora;notaSonora=function(c,s,m,...r){tocou.push(m);return f(c,s,m,...r)}};0")
    C2 = pg.evaluate("[...document.querySelectorAll('#pauta .nota')].map(g=>{let q=g.firstElementChild.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]})"); som = pg.evaluate("somAtual[0]"); assert len(C2) == len(notas)
    for k, (x, y) in enumerate(C2):
        pg.evaluate("tocou.length=0"); pg.mouse.click(x+6, y+2); pg.wait_for_timeout(120)
        assert pg.evaluate("tocou") == [som[k]] and pg.inner_text('#tituloPauta b') == notas[k] and pg.locator('#campo .soando').inner_text().split('\n')[-1] == notas[k], (k, notas)
        assert pg.evaluate("[...document.querySelectorAll('#pauta .nota')].map(x=>x.classList.contains('tocando'))") == [i == k for i in range(len(notas))]
    pg.wait_for_timeout(300); pg.screenshot(path=R+'acorde-so-nota.png'); assert pg.evaluate("el('estudo').offsetHeight") == alt, 'a tela não pula'
    pg.evaluate("tocou.length=0"); pg.mouse.move(*C2[0]); pg.mouse.down(); pg.mouse.move(*C2[-1], steps=25); pg.mouse.up(); assert pg.evaluate("tocou") == som, 'deslizar passa por todas, uma vez cada'
    pg.evaluate("tocou.length=0"); pg.mouse.move(*C2[0]); assert pg.evaluate("tocou") == [], 'sem apertar, não toca'
    pg.click('#campo button >> nth=2'); assert pg.inner_text('#tituloPauta b') == notas[2]
    pg.evaluate("parar()"); pg.click('#escutar'); pg.wait_for_timeout(100); assert pg.locator('#tituloPauta b').count() == 0 and pg.locator('#campo .soando').count() == 0; pg.evaluate("parar()")
    # Todos os instrumentos, com acordes grandes
    for i in pg.evaluate("Object.keys(INSTRUMENTOS)"):
        for c in (cod(0,'7','b9','#11','13'), cod(1,'7','9','11','13',bx='7'), cod(6,'7M','b9','11')):
            pg.evaluate("([i,c])=>{escolha.instrumento=i;escolha.um=c;aplicar();ordemAtual=listaAtual.slice();desenhar()}", [i, c])
            for k in range(12): pg.evaluate("k=>{posicao=k;desenhar()}", k); confere(i, 0)
    # Telas e idiomas
    for w, h in ((320, 568), (360, 740), (820, 1180), (1180, 820)):
        pg.set_viewport_size(dict(width=w, height=h)); pg.evaluate("escolha.instrumento='piano';aplicar();desenhar()"); assert pg.evaluate("document.documentElement.scrollWidth") == w; pg.wait_for_timeout(500); pg.screenshot(path=R+f'acorde-so-{w}.png')
        pg.click('#voltarOpcoes')
        for l in ('en', 'es', 'de', 'fr', 'it', 'pt'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()", l)
            ruim = pg.evaluate("[...document.querySelectorAll('#grupo-alcance button,#grupo-um button')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent)"); assert not ruim and pg.evaluate("document.documentElement.scrollWidth") == w, (w, l, ruim)
        pg.click('#principal')
    pg.set_viewport_size(dict(width=390, height=844))

    # Retomar depois de fechar; histórico, Evolução e cópia de segurança
    pg.evaluate("escolha.um='07e8'.replace('e8','8w');aplicar();ordemAtual=listaAtual.slice();posicao=3;desenhar();guardar()") if pg.evaluate("!!lerUm('078w')") else None
    tom = pg.inner_text('#tom'); pg.reload(); pg.wait_for_selector('#abertura', state='detached'); pg.click('#retomarBotao'); assert pg.inner_text('#tom') == tom
    pg.evaluate("registro.desde-=25000;anotar()"); a = pg.evaluate("Object.keys(lerHistorico().dias[diaLocal(new Date())])"); assert len(a) == 1 and a[0].startswith('acordes:um:'), a
    pg.click('#voltarOpcoes'); pg.click('[data-aba=evolucao]'); cif = pg.evaluate("a=>nomeDoAssunto(a,{})", a[0].split('|')[0]); assert cif in pg.inner_text('#evAssuntos'), cif
    pg.select_option('#evFiltro', a[0].split('|')[0]); assert pg.locator('#evEstudar').is_visible(); pg.click('#evEstudar'); assert pg.evaluate("ordemAtual.length") == 11 and pg.locator('#tom.cifra').count() == 1
    # Uma opção estragada no aparelho não quebra o app
    pg.evaluate("window.onpagehide=null;let s=JSON.parse(localStorage.getItem(CHAVE));s.escolha.um='0zzzz';s.ordem=[];s.pendente={escolha:{forma:'acordes',um:'x'},ordem:['C','G','D'],posicao:0};localStorage.setItem(CHAVE,JSON.stringify(s))")
    pg.reload(); pg.wait_for_selector('#abertura', state='detached'); assert pg.evaluate("escolha.um") == '0z8'; pg.click('#retomarBotao'); assert pg.inner_text('#tom') == 'C'
    # Sair para outras formas volta ao normal
    pg.click('#voltarOpcoes'); pg.click('[data-valor=escalas]'); assert not pg.locator('#grupo-alcance').is_visible() and pg.locator('#grupo-familia').is_visible(); pg.click('#principal'); assert pg.locator('#tom.cifra').count() == 0 and pg.locator('#tituloPauta.nota1').count() == 0 and pg.locator('#pauta .toque').count() == 0
    assert not e, e; b.close()
