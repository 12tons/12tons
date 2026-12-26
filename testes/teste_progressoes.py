"""Progressões: acordes certos, condução de vozes, baixo, partitura, histórico e retomada."""
import json, re
from comum import *

TIPOS = {'7M': (0,4,7,11), 'm7': (0,3,7,10), '7': (0,4,7,10), '7(b13)': (0,4,7,10), 'ø': (0,3,6,10), 'm6': (0,3,7,9), 'm(7M)': (0,3,7,11), '': (0,4,7), 'm': (0,3,7)}
BLUES = [0,0,0,0,5,5,0,0,7,5,0,7]
ESPERADO = {  # semitons desde a tônica e tipo; None = o acorde de chegada escolhido
    '141': [(0,'7M'),(5,'7M'),(0,'7M')], '151': [(0,'7M'),(7,'7'),(0,'7M')], '141m': [(0,None),(5,'m7'),(0,None)], '151m': [(0,None),(7,'7(b13)'),(0,None)],
    '251': [(2,'m7'),(7,'7'),(0,'7M')], '1625': [(0,'7M'),(9,'m7'),(2,'m7'),(7,'7')], '3625': [(4,'m7'),(9,'m7'),(2,'m7'),(7,'7')],
    '1564': [(0,''),(7,''),(9,'m'),(5,'')], 'blues': [(x,'7') for x in BLUES], '251m': [(2,'ø'),(7,'7(b13)'),(0,None)],
    '1625m': [(0,None),(8,'7M'),(2,'ø'),(7,'7(b13)')],
    'bluesm': [(0,None)]*4+[(5,'m7')]*2+[(0,None)]*2+[(8,'7'),(7,'7(b13)')]+[(0,None)]*2}
ALVO = {'m7': 'm7', 'm7M': 'm(7M)', 'm6': 'm6'}

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); cx = b.new_context(viewport=dict(width=390, height=844), locale='pt-BR', timezone_id='America/Bahia'); pg = cx.new_page()
    e = []; pg.on('pageerror', lambda x: e.append(str(x))); pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
    abre = lambda: (pg.goto(U), pg.click('#abertura')); v = lambda x: pg.locator(x).is_visible(); abre()
    n = 0; pior = 0; juntas = []; paralelas = []
    for ins, (_, tr, _) in pg.evaluate('INSTRUMENTOS').items():
        for k, esp in ESPERADO.items():
            for alvo in (ALVO if k.endswith('m') else ['m6']):
                for t, titulo, cifras, som, pauta, fora, bate in pg.evaluate("""([ins,k,alvo])=>{
                    Object.assign(escolha,{instrumento:ins,forma:'progressoes',prog:k,alvo}); aplicar(); tela='estudo';
                    return listaAtual.map(t=>{ordemAtual=[t];posicao=0;desenhar();
                      let vb=el('pauta').viewBox.baseVal, linhas=el('pauta').querySelectorAll('g[transform]').length, alt=vb.height/linhas;
                      let us=[...document.querySelectorAll('#pauta use')].map(u=>({c:u.closest('.coluna'),h:/preta|semibreve/.test(u.getAttribute('href')),g:u.closest('g[transform]'),r:u.getBBox()}));
                      let bate=0; us.forEach((a,i)=>us.slice(i+1).forEach(b=>{ if(a.g!==b.g||(a.c===b.c&&a.h&&b.h)) return; let A=a.r,B=b.r;
                        if(Math.min(A.x+A.width,B.x+B.width)-Math.max(A.x,B.x)>.6&&Math.min(A.y+A.height,B.y+B.height)-Math.max(A.y,B.y)>1.5) bate++; }));
                      return [t,el('tom').textContent,[...document.querySelectorAll('#campo li span')].map(x=>x.textContent),somAtual,
                        el('pauta').innerHTML, us.filter(u=>u.h&&(u.r.y<vb.y||u.r.y+u.r.height>vb.y+alt-14)).length, bate]});
                  }""", [ins, k, alvo]):
                    onde = (ins, k, alvo, titulo); raiz = pc(titulo.strip('m')); real = pc(t.strip('m')); n += 1
                    assert raiz == (real+tr) % 12 and not fora and not bate, (onde, fora, bate)
                    assert len(cifras) == len(som) == len(esp), onde
                    for c, s, (semi, tipo) in zip(cifras, som, esp):
                        tipo = ALVO[alvo] if tipo is None else tipo; nota, ct = re.fullmatch(r'([A-G](?:##|bb|#|b)?)(.*)', c).groups()
                        assert ct == tipo and pc(nota) == (raiz+semi) % 12, (onde, c)
                        baixo, *vozes = s; assert baixo % 12 == (real+semi) % 12 and baixo < vozes[0]-2 and vozes == sorted(vozes), (onde, c, s)
                        assert sorted(x % 12 for x in vozes) == sorted((real+semi+x) % 12 for x in TIPOS[tipo]), (onde, c, s)
                    for i in range(1, len(som)):
                        a, d = som[i-1], som[i]; passo = [y-x for x, y in zip(a[1:], d[1:])]; pior = max(pior, *map(abs, passo))
                        assert abs(d[0]-a[0]) <= 8, (onde, a, d)
                        if cifras[i] == cifras[i-1]: assert not any(passo), onde
                        elif len({(x > 0)-(x < 0) for x in passo}) == 1 and (passo[0] > 0) == (d[0] > a[0]): juntas.append((onde, cifras[i-1], cifras[i]))
                        # quintas e oitavas paralelas, entre quaisquer vozes e também com o baixo
                        for x in range(len(a)):
                            for y in range(x+1, len(a)):
                                if a[x] != d[x] and (a[y]-a[x]) % 12 == (d[y]-d[x]) % 12 in (0, 7): paralelas.append((ins, k, alvo, titulo, cifras[i-1], cifras[i], a, d))
                        # sétima da menor e da dominante resolve descendo por grau quando o baixo anda em quartas
                        if (d[0]-a[0]) % 12 == 5 and len(passo) == 4 and re.search(r'm7$|ø|7(\(b13\))?$', cifras[i-1]) and k not in ('blues', 'bluesm'):
                            sete = next(j for j, x in enumerate(a[1:]) if (x-a[0]) % 12 == 10); assert passo[sete] in (0, -1, -2), (onde, cifras[i-1:i+1], a, d)
    assert n == 17*12*(7+3*5), n; assert pior <= 3, pior; assert not paralelas, (len(paralelas), {(q[1], q[2]) for q in paralelas}, paralelas[:3]); assert not juntas, (len(juntas), {(j[0][1],j[0][2],j[1],j[2]) for j in juntas})

    # Uso: escolher, estudar, trocar o alvo no mesmo tom, reabrir e retomar
    pg.evaluate("localStorage.removeItem('sorteador_estado_v1')"); abre()
    pg.click('[data-valor=progressoes]'); assert v('#prog') and not v('#grupo-alvo') and not v('#grupo-tipo') and not v('#grupo-familia') and not v('#grupo-acorde')
    pg.click('#principal'); assert len(pg.locator('#campo li').all()) == 3; pg.click('#voltarOpcoes'); pg.select_option('#prog', '251m'); assert v('#grupo-alvo') and pg.inner_text('#principal') == 'Sortear'
    pg.click('#principal'); pg.click('#principal'); t = pg.inner_text('#tom'); pg.click('#voltarOpcoes'); pg.click('[data-valor=m7M]'); pg.click('#principal')
    assert pg.inner_text('#tom') == t and pg.locator('#campo li span').last.inner_text() == t+'(7M)' and 'ii–V–i • m(7M)' in pg.inner_text('#resumo')
    abre(); assert 'ii–V–i • m(7M)' in pg.inner_text('#retomarTexto') and pg.evaluate('[escolha.prog,escolha.alvo]') == ['251m', 'm7M']
    pg.click('#retomarBotao'); assert pg.inner_text('#tom') == t; pg.click('#escutar'); pg.wait_for_timeout(300); assert pg.locator('.tocando').count() == 1
    pg.click('#voltarOpcoes'); pg.click('[data-valor=escalas]'); assert v('#grupo-familia') and v('#grupo-tipo')   # as outras opções voltam

    # Evolução e cópia de segurança
    hist = {'progressoes:prog:251m|%d' % i: [1, 100] for i in range(9)}
    pg.evaluate("h=>localStorage.setItem('sorteador_historico_v1',JSON.stringify({dias:{[diaLocal(new Date())]:h},nomes:{}}))", hist); abre()
    pg.click('[data-aba=evolucao]'); pg.select_option('#evFiltro', 'progressoes:prog:251m'); assert 'Progressões • ii–V–i' in pg.inner_text('#evAssuntos') and 'Cm' in pg.inner_text('#evTons')
    copia = {'app': 'sortom', 'historico': {'dias': {'2026-01-02': {'progressoes:prog:blues|3': [1, 50], 'progressoes:prog:xyz|3': [1, 50], 'progressoes:tonal:maior|3': [1, 50], 'acordes:prog:251|3': [1, 50]}}, 'nomes': {}}}
    pg.set_input_files('#evArquivo', files=[dict(name='c.json', mimeType='application/json', buffer=json.dumps(copia).encode())]); pg.wait_for_timeout(300)
    assert pg.evaluate("Object.keys(lerHistorico().dias['2026-01-02'])") == ['progressoes:prog:blues|3']
    pg.select_option('#evFiltro', 'progressoes:prog:251m'); pg.click('#evEstudar'); assert '1 de 3' in pg.inner_text('#posicao') and pg.evaluate('escolha.prog') == '251m'

    # Larguras e idiomas
    for w in (320, 360, 390):
        pg.set_viewport_size(dict(width=w, height=740))
        for l in ('en', 'es', 'de', 'fr', 'it', 'pt'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()", l)
            for k in ESPERADO:
                x = pg.evaluate("""k=>{let r=[];Object.assign(escolha,{forma:'progressoes',prog:k,alvo:'m7M'});aplicar();
                  for(const onde of ['opcoes','estudo']){ordemAtual=[listaAtual[7]];posicao=0;tela=onde;desenhar();
                    r.push(document.documentElement.scrollWidth,[...document.querySelectorAll('.seg button,#campo button,#campo span')].filter(b=>b.offsetParent&&b.scrollWidth>b.clientWidth+1).map(b=>b.innerText).join())}
                  return r}""", k)
                assert x == [w, '', w, ''], (w, l, k, x)
    assert 'undefined' not in pg.inner_text('body') and not e, e; b.close()
