"""Progressões da pessoa: montar, editar, apagar, link, importar, cópia de segurança, grafia, partitura e vozes."""
import json, random, re
from collections import Counter
from comum import *

TIPOS = ['7M','7','m7','ø','6','m6','m(7M)','°','7(b13)','7sus4','','m']
INT = {'7M':(0,4,7,11),'7':(0,4,7,10),'m7':(0,3,7,10),'ø':(0,3,6,10),'6':(0,4,7,9),'m6':(0,3,7,9),'m(7M)':(0,3,7,11),'°':(0,3,6,9),'7(b13)':(0,4,7,10),'7sus4':(0,5,7,10),'':(0,4,7),'m':(0,3,7)}
random.seed(5)
A = lambda *l: [[n, TIPOS.index(t)] for n, t in l]
FIXAS = [(0, A((0,'7M'),(9,'7'),(2,'m7'),(7,'7'))), (0, A((2,'m7'),(1,'7'),(0,'7M'))), (0, A((0,'7M'),(1,'°'),(2,'m7'),(3,'°'),(4,'m7'),(9,'7'),(2,'m7'),(7,'7'))),
         (0, A((0,''),(10,''),(5,''),(0,''))), (0, A((0,''),(5,'7M'),(7,'7sus4'),(7,'7'),(0,'6'))), (1, A((0,'m'),(10,''),(8,''),(7,'7'))), (1, A((0,'m(7M)'),(0,'m7'),(0,'m6'),(8,'7M'),(1,'7M'),(7,'7(b13)')))]
SORTE = [(random.random() < .5, [[random.randrange(12), random.randrange(12)] for _ in range(random.randint(2, 16))]) for _ in range(60)]

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    def novo(guia=False):
        cx = b.new_context(viewport=dict(width=390, height=844), locale='pt-BR', timezone_id='America/Bahia', accept_downloads=True, permissions=['clipboard-read','clipboard-write'])
        q = cx.new_page(); q.on('pageerror', lambda x: e.append(str(x)))
        if not guia: q.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
        return q
    pg = novo(); abre = lambda q=pg: (q.goto(U), q.click('#abertura')); v = lambda x, q=pg: q.locator(x).is_visible(); W = lambda q=pg: q.wait_for_timeout(250)
    acordes = lambda: pg.evaluate("[...document.querySelectorAll('#epAcordes button')].map(x=>x.lastChild.textContent)")
    nota = lambda *l: [pg.click(f'#epNotas [data-n="{n}"]') for n in l]
    tipo = lambda t: pg.click(f'#epTipos [data-k="{TIPOS.index(t)}"]')

    # Montar
    abre(); pg.click('[data-valor=progressoes]'); assert v('#novaProg') and v('#importarProg') and not v('#editarProg') and not v('#compartilharProg')
    pg.click('#novaProg'); W(); pg.click('#editorProg .principal'); assert 'pelo menos dois' in pg.inner_text('#epErro') and not v('#epTipos')
    nota(0, 9, 2, 7); assert acordes() == ['C7M','Am7','Dm7','G7']; pg.click('#epAcordes [data-i="1"]'); tipo('7'); assert acordes()[1] == 'A7'
    pg.click('#epAcordes [data-i="2"]'); nota(1); assert acordes() == ['C7M','A7','Dm7','Db7','G7']   # entra depois do acorde marcado
    pg.click('#epMover [data-mover="1"]'); assert acordes()[3:] == ['G7','Db7']; pg.click('#epMover [data-mover="0"]'); assert acordes() == ['C7M','A7','Dm7','G7']
    pg.fill('#epNome', 'Volta <b>x</b> & "Zé"'); W(); pg.screenshot(path=R+'editor.png'); pg.click('#editorProg .principal'); assert not v('#editorProg') and v('#editarProg') and v('#compartilharProg') and not v('#grupo-alvo')
    pg.click('[data-valor=escolhido]'); pg.click('#principal'); assert 'Volta <b>x</b> & "Zé"' in pg.inner_text('#tituloPauta') and pg.inner_text('#campo').split() == ['I','C7M','VI','A7','ii','Dm7','V','G7']
    pg.click('#principal'); t = pg.inner_text('#tom'); abre(); assert 'Volta <b>x</b>' in pg.inner_text('#retomarTexto'); pg.click('#retomarBotao'); assert pg.inner_text('#tom') == t and pg.locator('#campo li').count() == 4
    # Editar mantém o tom; trocar para menor zera o ciclo
    pg.click('#voltarOpcoes'); W(); pg.click('#editarProg'); nota(0); pg.click('#editorProg .principal'); assert pg.inner_text('#principal') == 'Continuar'; pg.click('#principal'); assert pg.inner_text('#tom') == t and pg.locator('#campo li').count() == 5
    pg.click('#voltarOpcoes'); W(); pg.click('#editarProg'); pg.click('#epTom [data-menor="1"]'); pg.click('#editorProg .principal'); assert pg.inner_text('#principal') == 'Começar'; pg.click('#principal'); assert pg.inner_text('#tom') == 'Cm'
    # Outra, menor, com nome repetido e nome automático; limite de 16
    pg.click('#voltarOpcoes'); W(); pg.click('#novaProg'); nota(2, 7, 0); assert acordes() == ['Dø','G7(b13)','Cm6']; pg.fill('#epNome', 'volta <B>x</b> & "zé"'); pg.click('#editorProg .principal'); assert 'Já existe' in pg.inner_text('#epErro')
    nota(*[5]*13); assert len(acordes()) == 16 and pg.is_disabled('#epNotas [data-n="0"]'); pg.fill('#epNome', ''); pg.click('#editorProg .principal'); assert pg.evaluate('progs[1].nome') == 'Progressão 1'

    # Link: enviar todas, abrir em outro aparelho, não duplicar, recusar lixo, colar na janela errada
    pg.click('#compartilharProg'); W(); pg.click('#envioLista .todas'); pg.click('#envioCopiar'); W(); link = pg.evaluate('navigator.clipboard.readText()'); pg.click('#envio form button'); assert '#progressoes=' in link
    al = novo(True); al.goto(link.replace('https://12tons.github.io/12tons/', U)); al.wait_for_timeout(3300); assert v('#entrada', al) and al.locator('#entradaLista li').count() == 2 and al.url == U and 'C7M' not in al.inner_text('#entradaErro')
    al.click('#entradaForm .principal'); al.click('#guiaPular'); limpa = "progs.map(({nome,menor,acordes})=>[nome,!!menor,acordes])"; assert al.evaluate(limpa) == pg.evaluate(limpa) and v('#prog', al)
    al.click('#importarProg'); al.fill('#entradaTexto', 'olha: '+link); al.click('#entradaForm .principal'); assert al.evaluate('progs.length') == 2
    al.click('#importarProg'); al.fill('#entradaTexto', '#progressoes=M00.curta~M0c71.tipo~X0071.x~M0071.%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E~m0071'); al.click('#entradaForm .principal'); assert al.evaluate('progs.slice(2).map(c=>c.nome)') == ['<img src=x onerror=alert(1)>'] and al.locator('img:not(#evImagem)').count() == 0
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

    # Grafia, partitura e vozes
    n = 0; paral = Counter(); total = 0; pior = Counter(); linhas = Counter(); dobr = Counter()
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
                    ac.flatMap(([n,k])=>acordeLivre(escrito(t).replace('m',''),n,TIPOS_LIVRES[k],!!menor).notas)]});
              }""", [ins, menor, ac]):
                onde = (ins, idx, titulo, cifras); raiz = pc(titulo.strip('m')); real = pc(t.strip('m')); n += 1; linhas[nl] += 1
                assert not fora and not bate, (onde, fora, bate)
                assert all(len(x) < 4 for x in nomes), (onde, nomes)
                for c, s, (semi, k) in zip(cifras, som, ac, strict=True):
                    nt, ct = re.fullmatch(r'([A-G](?:#|b)?)(.*)', c).groups(); assert ct == TIPOS[k] and pc(nt) == (raiz+semi) % 12, (onde, c)
                    baixo, *vz = s; assert baixo % 12 == (real+semi) % 12 and baixo < vz[0]-2 and vz == sorted(set(vz)) and sorted(x % 12 for x in vz) == sorted((real+semi+x) % 12 for x in INT[ct]), (onde, c, s)
                for a, d in zip(som, som[1:]):
                    if len(a) != len(d) or a == d: continue
                    total += 1; ruim = sum(a[x] != d[x] and (a[y]-a[x]) % 12 == (d[y]-d[x]) % 12 in (0, 7) for x in range(len(a)) for y in range(x+1, len(a)))
                    chave = 'fixas' if idx < len(FIXAS) else 'sorteadas'; paral[chave] += bool(ruim); pior[max(abs(y-x) for x, y in zip(a[1:], d[1:]))] += 1
                    if ruim and idx < len(FIXAS): dobr[(idx, cifras[som.index(a)], titulo)] += 1
    assert total > 40000 and not any(paral.values()), (total, paral, dobr.most_common(5)); assert sum(v for k, v in pior.items() if k > 4) < total*.01, pior

    # Janelas em 6 idiomas
    pg.evaluate("([m,a])=>{progs=[{id:'pteste01',nome:'X',menor:!!m,acordes:a}];escolha.prog='pteste01';aplicar();tela='opcoes';desenhar()}", [1, FIXAS[6][1]])
    for w, h in ((320, 568), (360, 740), (390, 844)):
        pg.set_viewport_size(dict(width=w, height=h))
        for l in ('en','es','de','fr','it','pt'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()", l); pg.click('#editarProg')
            x = pg.evaluate("[document.documentElement.scrollWidth,[...document.querySelectorAll('#editorProg button,.links button')].filter(b=>b.offsetParent&&b.scrollWidth>b.clientWidth+1).map(b=>b.innerText).join(),el('editorProg').scrollWidth-el('editorProg').clientWidth]")
            assert x == [w, '', 0] and 'undefined' not in pg.inner_text('body'), (w, l, x); pg.click('#epCancelar')
    assert not e, e; b.close()
