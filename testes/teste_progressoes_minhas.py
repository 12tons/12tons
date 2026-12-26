"""Progressões da pessoa: montar, editar, apagar, link, importar, cópia de segurança, grafia, partitura e vozes."""
import json, random, re
from collections import Counter
from itertools import combinations
from comum import *

# Teoria escrita de novo aqui, sem olhar para o app: cifra -> (tipo, sétima, tensões)
TENS = ['b9','9','#9','11','#11','b13','13']; TS = dict(zip(TENS, (1,2,3,5,6,8,9)))
BASE_ = {'': (0,0,(0,4,7)), '6': (0,1,(0,4,7,9)), '7': (0,2,(0,4,7,10)), '7M': (0,3,(0,4,7,11)), 'm': (1,0,(0,3,7)), 'm6': (1,1,(0,3,7,9)), 'm7': (1,2,(0,3,7,10)), 'm(7M)': (1,3,(0,3,7,11)),
         '(#5)': (2,0,(0,4,8)), '7(#5)': (2,2,(0,4,8,10)), '7M(#5)': (2,3,(0,4,8,11)), 'ø': (3,2,(0,3,6,10)), '°': (4,2,(0,3,6,9)), 'sus4': (5,0,(0,5,7)), '7sus4': (5,2,(0,5,7,10)), 'sus2': (6,0,(0,2,7)), '7sus2': (6,2,(0,2,7,10))}
def separa(cifra):
    """'7(b9,13)/F' -> base, tensões, baixo"""
    c, _, baixo = cifra.partition('/'); tens = []
    m = re.search(r'\(([^)]*)\)$', c)
    if m:
        partes = m[1].split(','); tens = [x for x in partes if x in TS]; resto = [x for x in partes if x not in TS]
        c = c[:m.start()] + (f'({",".join(resto)})' if resto else '')
    return c, tens, baixo
def notas_de(cifra):
    """Notas que precisam soar: com tensões, sai a 5ª justa, se houver sexta ou sétima"""
    c, tens, _ = separa(cifra); return set(BASE_[c][2]) - ({7} if tens and len(BASE_[c][2]) > 3 else set()) | {TS[x] for x in tens}
def A(*l):
    o = []
    for n, cifra, *b in l:
        c, tens, _ = separa(cifra); o.append([n, *BASE_[c][:2], sum(1 << TENS.index(x) for x in tens), *(b or [-1])])
    return o
random.seed(5)
FIXAS = [(0, A((0,'7M'),(9,'7'),(2,'m7'),(7,'7'))), (0, A((2,'m7'),(1,'7'),(0,'7M'))), (0, A((0,'7M'),(1,'°'),(2,'m7'),(3,'°'),(4,'m7'),(9,'7'),(2,'m7'),(7,'7'))),
         (0, A((0,''),(10,''),(5,''),(0,''))), (0, A((0,''),(5,'7M'),(7,'7sus4'),(7,'7'),(0,'6'))), (1, A((0,'m'),(10,''),(8,''),(7,'7'))), (1, A((0,'m(7M)'),(0,'m7'),(0,'m6'),(8,'7M'),(1,'7M'),(7,'7(b13)'))),
         (0, A((2,'m7'),(7,'7(b9,13)'),(0,'6'))), (0, A((2,'m7'),(7,'7(b9,#11,13)'),(0,'7M'))), (0, A((2,'m7(9)'),(7,'7(13)'),(0,'7M(9)'))), (0, A((0,'6'),(9,'7(b9,#11,13)'),(2,'m7'),(7,'7(b9,#11,13)'),(0,'6'))),
         (0, A((0,'7M'),(10,'7(9,#11)'),(0,'7M'),(1,'7(9,#11)'),(0,'7M'))), (1, A((2,'ø'),(7,'7(#9,b13)'),(0,'m(7M)'))), (1, A((0,'m(7M)'),(2,'ø'),(3,'7M(#5)'),(5,'m7'),(7,'7(b9,b13)'),(8,'7M'),(11,'°'),(0,'m(7M)'))),
         (1, A((0,'m6'),(2,'m7'),(3,'7M(#5)'),(5,'7(9,#11)'),(7,'7(b13)'),(9,'ø'),(11,'ø'),(0,'m6'))), (0, A((0,''),(0,'(#5)'),(5,''),(5,'m'))), (0, A((0,''),(7,'',11),(9,'m'),(5,''),(0,'',4),(7,'7',2),(0,'')))]

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    def novo(guia=False):
        cx = b.new_context(viewport=dict(width=390, height=844), locale='pt-BR', timezone_id='America/Bahia', accept_downloads=True, permissions=['clipboard-read','clipboard-write'])
        q = cx.new_page(); q.on('pageerror', lambda x: e.append(str(x)))
        if not guia: q.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
        return q
    pg = novo(); abre = lambda q=pg: (q.goto(U), q.click('#abertura')); v = lambda x, q=pg: q.locator(x).is_visible(); W = lambda q=pg: q.wait_for_timeout(250)
    acordes = lambda: pg.evaluate("[...document.querySelectorAll('#epAcordes [data-i] span')].map(x=>x.textContent)")
    nota = lambda *l: [pg.click(f'#epNotas [data-n="{n}"]') for n in l]
    marca = lambda i: pg.click(f'#epAcordes [data-i="{i}"]'); mais = lambda: pg.click('#epAcordes .mais'); tens = lambda *l: [pg.click(f'#epTensoes button:text-is("{x}")') for x in l]
    preso = lambda x: pg.is_disabled(f'#epTensoes button:text-is("{x}")')

    # Montar
    abre(); pg.click('[data-valor=progressoes]'); assert v('#novaProg') and v('#importarProg') and not v('#editarProg') and not v('#compartilharProg')
    pg.click('#novaProg'); W(); pg.click('#editorProg .principal'); assert 'pelo menos dois' in pg.inner_text('#epErro') and not v('#epDetalhe') and pg.is_disabled('#epOuvir')
    nota(0, 9, 2, 7); assert acordes() == ['C7M','Am7','Dm7','G7'] and not v('#epDetalhe'); marca(1); assert v('#epDetalhe'); pg.click('#epTipos [data-tipo="0"]'); assert acordes()[1] == 'A7'
    nota(8); assert acordes()[1] == 'Ab7' and len(acordes()) == 4; nota(9)   # com um acorde marcado, a nota troca a fundamental
    # Tensões: ligam, desligam, substituem a vizinha, param no limite de 6 vozes
    marca(3); tens('b9', '13'); assert acordes()[3] == 'G7(b9,13)'; tens('#11'); assert acordes()[3] == 'G7(b9,#11,13)' and not preso('#9') and not preso('b13') and not preso('9')
    tens('b13'); assert acordes()[3] == 'G7(b9,#11,b13)'; tens('9'); assert acordes()[3] == 'G7(9,#11,b13)'; tens('b13', '9'); assert acordes()[3] == 'G7(#11)'; tens('9'); assert acordes()[3] == 'G7(9,#11)'
    pg.click('#epSetimas [data-x="1"]'); assert acordes()[3] == 'G6(9,#11)' and preso('13'); pg.click('#epTipos [data-tipo="4"]'); assert acordes()[3] == 'G°(9)' and pg.is_disabled('#epSetimas [data-x="3"]')
    pg.click('#epTipos [data-tipo="0"]'); tens('9'); pg.select_option('#epBaixo', '11'); assert acordes()[3] == 'G7/B'; pg.select_option('#epBaixo', '-1'); assert acordes()[3] == 'G7'
    # Escutar no editor: só o acorde marcado, ou tudo
    pg.evaluate("window.log=[];{let f=notaSonora;notaSonora=(c,s,m,q,d,g)=>{log.push(m);return f(c,s,m,q,d,g)}};0"); L = lambda: pg.evaluate("()=>{let l=log.slice();log.length=0;return l}")
    assert L() == []; pg.click('#epOuvir'); W(); assert sorted({x % 12 for x in L()}) == [2,5,7,11] and pg.locator('#epAcordes .tocando').count() == 1; mais(); assert pg.locator('.tocando').count() == 0
    assert pg.inner_text('#epOuvir') == 'Escutar tudo'; pg.click('#epOuvir'); W(); assert len(L()) == 20
    nota(1); marca(4); pg.click('#epMover [data-mover="-1"]'); assert acordes()[3:] == ['Db7','G7']; pg.click('#epMover [data-mover="0"]'); assert acordes() == ['C7M','A7','Dm7','G7'] and not v('#epDetalhe')
    pg.fill('#epNome', 'Volta <b>x</b> & "Zé"'); W(); pg.screenshot(path=R+'editor.png'); pg.click('#editorProg .principal'); assert not v('#editorProg') and v('#editarProg') and v('#compartilharProg') and not v('#grupo-alvo')
    pg.click('[data-valor=escolhido]'); pg.click('#principal'); assert 'Volta <b>x</b> & "Zé"' in pg.inner_text('#tituloPauta') and pg.inner_text('#campo').split() == ['I','C7M','VI','A7','ii','Dm7','V','G7']
    pg.click('#principal'); t = pg.inner_text('#tom'); abre(); assert 'Volta <b>x</b>' in pg.inner_text('#retomarTexto'); pg.click('#retomarBotao'); assert pg.inner_text('#tom') == t and pg.locator('#campo li').count() == 4
    # Editar mantém o tom; trocar para menor zera o ciclo
    pg.click('#voltarOpcoes'); W(); pg.click('#editarProg'); nota(0); pg.click('#editorProg .principal'); assert pg.inner_text('#principal') == 'Continuar'; pg.click('#principal'); assert pg.inner_text('#tom') == t and pg.locator('#campo li').count() == 5
    pg.click('#voltarOpcoes'); W(); pg.click('#editarProg'); pg.click('#epTom [data-menor="1"]'); pg.click('#editorProg .principal'); assert pg.inner_text('#principal') == 'Começar'; pg.click('#principal'); assert pg.inner_text('#tom') == 'Cm'
    # Outra, menor, com nome repetido e nome automático; limite de 16
    pg.click('#voltarOpcoes'); W(); pg.click('#novaProg'); nota(2, 7, 0); assert acordes() == ['Dø','G7(b9,b13)','Cm(7M)'];
    mais() if v('#epDetalhe') else 0; graus = {'natural': ((0,2,3,5,7,8,10), 'Cm7 Dø Eb7M Fm7 Gm7 Ab7M Bb7'), 'harmonica': ((0,2,3,5,7,8,11), 'Cm(7M) Dø Eb7M(#5) Fm7 G7(b9,b13) Ab7M B°'), 'melodica': ((0,2,3,5,7,9,11), 'Cm6 Dm7 Eb7M(#5) F7(9,#11) G7(b13) Aø Bø')}
    for esc, (ns, cs) in graus.items():
        pg.click(f'#epEscala [data-escala={esc}]'); nota(*ns); assert acordes()[3:] == cs.split(), (esc, acordes()); [(marca(3), pg.click('#epMover [data-mover="0"]')) for _ in ns]
    pg.fill('#epNome', 'volta <B>x</b> & "zé"'); pg.click('#editorProg .principal'); assert 'Já existe' in pg.inner_text('#epErro')
    nota(*[5]*13); assert len(acordes()) == 16 and pg.is_disabled('#epNotas [data-n="0"]'); pg.fill('#epNome', ''); pg.click('#editorProg .principal'); assert pg.evaluate('progs[1].nome') == 'Progressão 1'

    # Link: enviar todas, abrir em outro aparelho, não duplicar, recusar lixo, colar na janela errada
    pg.click('#compartilharProg'); W(); pg.click('#envioLista .todas'); pg.click('#envioCopiar'); W(); link = pg.evaluate('navigator.clipboard.readText()'); pg.click('#envio form button'); assert '#progressoes=' in link
    al = novo(True); al.goto(link.replace('https://12tons.github.io/12tons/', U)); al.wait_for_timeout(3300); assert v('#entrada', al) and al.locator('#entradaLista li').count() == 2 and al.url == U and 'C7M' not in al.inner_text('#entradaErro')
    al.click('#entradaForm .principal'); al.click('#guiaPular'); limpa = "progs.map(({nome,menor,acordes})=>[nome,!!menor,acordes])"; assert al.evaluate(limpa) == pg.evaluate(limpa) and v('#prog', al)
    al.click('#importarProg'); al.fill('#entradaTexto', 'olha: '+link); al.click('#entradaForm .principal'); assert al.evaluate('progs.length') == 2
    al.click('#importarProg'); al.fill('#entradaTexto', '#progressoes=M03000.curta~M03000zz000.tipo~M0300072zz0.tens~X0300072000.x~M0300072000.%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E~m0300072000'); al.click('#entradaForm .principal'); assert al.evaluate('progs.slice(2).map(c=>c.nome)') == ['<img src=x onerror=alert(1)>'] and al.locator('img:not(#evImagem)').count() == 0
    al.click('#importarProg'); al.fill('#entradaTexto', 'nada'); al.click('#entradaForm .principal'); assert 'nenhuma progressão' in al.inner_text('#entradaErro')
    al.fill('#entradaTexto', 'https://12tons.github.io/12tons/#colecoes=e037.Tri'); al.click('#entradaForm .principal'); assert al.evaluate('colecoes.length') == 1 and al.evaluate('escolha.forma') == 'escalas'
    al.evaluate("location.hash='#colecoes=e0369.Dim'"); W(al); assert 'Coleções recebidas' in al.inner_text('#entradaTitulo'); al.click('#entradaCancelar')

    # Histórico guarda o nome mesmo depois de apagar; cópia de segurança leva as progressões
    pid = pg.evaluate('progs[0].id'); pg.evaluate("id=>localStorage.setItem('sorteador_historico_v1',JSON.stringify({dias:{[diaLocal(new Date())]:{['progressoes:prog:'+id+'|0']:[1,90]}},nomes:{[id]:progs[0].nome}}))", pid); abre()
    pg.click('[data-aba=evolucao]'); assert 'Volta <b>x</b>' in pg.inner_text('#evAssuntos')
    with pg.expect_download() as dl: pg.click('#evSalvar')
    dl.value.save_as(R+'c.json'); assert len(json.load(open(R+'c.json'))['progressoes']) == 2
    q = novo(); abre(q); q.click('[data-aba=evolucao]'); q.set_input_files('#evArquivo', R+'c.json'); W(q); assert q.evaluate(limpa) == pg.evaluate(limpa) and 'Volta <b>x</b>' in q.inner_text('#evAssuntos')
    q.set_input_files('#evArquivo', R+'c.json'); W(q); assert q.evaluate('progs.length') == 2
    pg.select_option('#evFiltro', index=1); pg.click('#evEstudar'); assert '1 de 11' in pg.inner_text('#posicao'); pg.click('#voltarOpcoes'); W()
    for k in range(2): pg.select_option('#prog', pg.evaluate('progs[0].id')); pg.click('#editarProg'); pg.click('#epApagar'); assert pg.evaluate('progs.length') == 2-k; pg.click('#epApagar')
    assert pg.evaluate('[progs.length,escolha.prog]') == [0, '251'] and not v('#editarProg'); abre(); assert not v('#retomar'); pg.click('[data-aba=evolucao]'); assert 'Volta <b>x</b>' in pg.inner_text('#evAssuntos')
    pg.select_option('#evFiltro', index=1); assert not v('#evEstudar')

    # Todos os acordes possíveis: cifra, notas e nomes conferem com a teoria
    todos = pg.evaluate("""()=>{let o=[],vistos=new Set();
      for(let t=0;t<7;t++)for(let x=0;x<4;x++)for(let m=0;m<128;m++)for(const b of [-1,4]){let a=ajustar([7,t,x,m,b]),k=a.join();if(vistos.has(k))continue;vistos.add(k);
        for(const r of ['C','F#','Db'])for(const menor of [false,true]){let c=acordeLivre(r,a,menor);o.push([a,r,c.cifra,c.raiz,c.notas,ajustar(a).join()===k])}}
      return o}""")
    vozes_max = Counter()
    for a, r_, cifra, baixo, ns, estavel in todos:
        raiz, resto = re.fullmatch(r'([A-G](?:#|b)?)(.*)', cifra).groups(); rz = (pc(r_)+7) % 12; assert estavel and pc(raiz) == rz, (a, r_, cifra)
        c, tens_, bx = separa(resto); assert BASE_[c][:2] == (a[1], a[2]) and tens_ == [x for i, x in enumerate(TENS) if a[3] >> i & 1], (a, cifra)
        soa = {(pc(x)-rz) % 12 for x in ns}; tem = {(pc(baixo)-rz) % 12} | soa
        assert (pc(baixo) == (pc(r_)+a[4]) % 12) if a[4] >= 0 else baixo == raiz, (a, cifra, baixo)
        assert tem == notas_de(resto) | {(pc(baixo)-rz) % 12} and len(soa) == len(ns) and all(len(x) < 4 for x in ns), (a, r_, cifra, ns)
        assert len({x[0] for x in ns}) == len(ns), (a, r_, cifra, ns); vozes_max[len(ns)+1] += 1
        if len(tens_) == 2: assert len(ns)+1 in (5, 6), (cifra, ns)
        if len(tens_) == 3: assert len(ns)+1 == 6, (cifra, ns)
    assert len(todos) > 1500 and max(vozes_max) == 6, (len(todos), vozes_max)
    possiveis = pg.evaluate("""()=>{let o=new Set();for(let t=0;t<7;t++)for(let x=0;x<4;x++)for(let m=0;m<128;m++)o.add(ajustar([0,t,x,m,-1]).slice(1,4).join());return [...o].map(x=>x.split(',').map(Number))}""")
    def solto():
        n = random.randrange(12); a = [n, *random.choice(possiveis), -1]
        if random.random() < .12: a[4] = random.choice([x for x in range(12) if x != n])
        return pg.evaluate("a=>ajustar(a)", a)
    SORTE = [(random.random() < .5, [solto() for _ in range(random.randint(2, 16))]) for _ in range(50)]

    # Grafia, partitura e vozes
    n = 0; paral = Counter(); total = 0; pior = Counter(); solta = Counter(); linhas = Counter(); dobr = Counter()
    for ins in ('piano','saxMib','saxSib','trompa','viola','cello','violao','tuba'):
        tr = pg.evaluate('INSTRUMENTOS')[ins][1]
        for idx, (menor, ac) in enumerate(FIXAS+SORTE):
            for t, titulo, cifras, som, fora, bate, nl, nomes in pg.evaluate("""([ins,menor,ac])=>{
                progs=[{id:'pteste01',nome:'X',menor:!!menor,acordes:ac}]; Object.assign(escolha,{instrumento:ins,forma:'progressoes',prog:'pteste01'}); aplicar(); tela='estudo';
                return listaAtual.map(t=>{ordemAtual=[t];posicao=0;desenhar();
                  let vb=el('pauta').viewBox.baseVal, gs=el('pauta').querySelectorAll('g[transform]').length, alt=vb.height/gs;
                  let us=[...document.querySelectorAll('#pauta use')].map(u=>({c:u.closest('.coluna'),h:/preta|semibreve/.test(u.getAttribute('href')),g:u.closest('g[transform]'),r:u.getBBox()}));
                  let bate=0; us.forEach((a,i)=>{ if(a.r.x+a.r.width>340) bate++; us.slice(i+1).forEach(b=>{ if(a.g!==b.g||(a.h&&b.h&&a.c===b.c)) return; let A=a.r,B=b.r;
                    if(Math.min(A.x+A.width,B.x+B.width)-Math.max(A.x,B.x)>.6&&Math.min(A.y+A.height,B.y+B.height)-Math.max(A.y,B.y)>5) bate++; }); });
                  return [t,el('tom').textContent,[...document.querySelectorAll('#campo li span')].map(x=>x.textContent),somAtual,us.filter(u=>u.h&&(u.r.y<vb.y||u.r.y+u.r.height>vb.y+alt-14)).length,bate,gs,
                    ac.flatMap(a=>acordeLivre(escrito(t).replace('m',''),a,!!menor).notas)]});
              }""", [ins, menor, ac]):
                onde = (ins, idx, titulo, cifras); raiz = pc(titulo.strip('m')); real = pc(t.strip('m')); n += 1; linhas[nl] += 1
                assert not fora and not bate, (onde, fora, bate)
                assert all(len(x) < 4 for x in nomes), (onde, nomes)
                for c, s, a in zip(cifras, som, ac, strict=True):
                    nt, resto = re.fullmatch(r'([A-G](?:#|b)?)(.*)', c).groups(); assert pc(nt) == (raiz+a[0]) % 12, (onde, c)
                    baixo, *vz = s; pb = (real+(a[4] if a[4] >= 0 else a[0])) % 12; assert baixo % 12 == pb and baixo < vz[0]-2 and vz == sorted(set(vz)), (onde, c, s)
                    assert {x % 12 for x in s} == {(real+a[0]+x) % 12 for x in notas_de(resto)} | {pb}, (onde, c, s)
                for a, d in zip(som, som[1:]):
                    if a == d: continue
                    if len(a) != len(d):   # vozes entram ou saem: vale a melhor correspondência
                        curta, longa = sorted((a[1:], d[1:]), key=len); m = min(combinations(longa, len(curta)), key=lambda c: sum(abs(x-y) for x, y in zip(c, curta)))
                        a, d = ([a[0], *curta], [d[0], *m]) if len(a) < len(d) else ([a[0], *m], [d[0], *curta])
                    total += 1; ruim = sum(a[x] != d[x] and (a[y]-a[x]) % 12 == (d[y]-d[x]) % 12 in (0, 7) for x in range(len(a)) for y in range(x+1, len(a)))
                    chave = 'fixas' if idx < len(FIXAS) else 'sorteadas'; paral[chave] += bool(ruim); (pior if chave == 'fixas' else solta)[max(abs(y-x) for x, y in zip(a[1:], d[1:]))] += 1
                    if ruim: dobr[(idx, len(a), len(d))] += 1
    # Nas progressões de verdade, nenhuma paralela. Nas sorteadas (acordes sem lógica musical), às vezes não há saída
    assert total > 30000 and paral['fixas'] == 0 and paral['sorteadas'] < total*.012, (total, paral, dobr.most_common(5))
    assert max(pior) <= 7 and sum(v for k, v in pior.items() if k > 4) < sum(pior.values())*.01, pior; assert max(solta) <= 8, solta

    # Janelas em 6 idiomas
    pg.evaluate("([m,a])=>{progs=[{id:'pteste01',nome:'X',menor:!!m,acordes:a}];escolha.prog='pteste01';aplicar();tela='opcoes';desenhar()}", [1, FIXAS[13][1]])
    for w, h in ((320, 568), (360, 740), (390, 844)):
        pg.set_viewport_size(dict(width=w, height=h))
        for l in ('en','es','de','fr','it','pt'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()", l); pg.click('#editarProg'); marca(4)
            x = pg.evaluate("[document.documentElement.scrollWidth,[...document.querySelectorAll('#editorProg button,.links button')].filter(b=>b.offsetParent&&b.scrollWidth>b.clientWidth+1).map(b=>b.innerText).join(),el('editorProg').scrollWidth-el('editorProg').clientWidth]")
            assert x == [w, '', 0] and 'undefined' not in pg.inner_text('body'), (w, l, x); pg.click('#epCancelar')
    assert not e, e; b.close()
