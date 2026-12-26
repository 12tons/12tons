"""As cifras do campo harmônico batem com as notas da escala, em todos os tons e instrumentos."""
import re
from comum import *

# Intervalos de cada cifra: tríades e tétrades (as tensões entre parênteses não mudam a tétrade)
TRI = {'': (0,4,7), 'm': (0,3,7), '°': (0,3,6), '(#5)': (0,4,8)}
TET = {'7M': (0,4,7,11), 'm7': (0,3,7,10), '7': (0,4,7,10), 'ø': (0,3,6,10), '°': (0,3,6,9), 'm(7M)': (0,3,7,11), 'm6': (0,3,7,9),
      
       '7M(#5)': (0,4,8,11), '7(#11)': (0,4,7,10), '7(b13)': (0,4,7,10)}

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); pg = b.new_page(locale='pt-BR'); e = []; pg.on('pageerror', lambda x: e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura'); n = 0
    for ins, (_, tr, _) in pg.evaluate('INSTRUMENTOS').items():
        for modo, iv in SC.items():
            for ac, tabela in (('triade', TRI), ('tetrade', TET)):
                for t, titulo, cifras in pg.evaluate("""([ins,modo,ac])=>{
                    Object.assign(escolha,{instrumento:ins,forma:'acordes',familia:'tonal',acorde:ac,tipo:modo==='maior'?'maior':'menor'});
                    if(modo!=='maior') escolha.menor=modo;
                    aplicar(); tela='estudo';
                    return listaAtual.map(t=>{ordemAtual=[t];posicao=0;desenhar();
                      return [t,el('tom').textContent,[...document.querySelectorAll('#campo li span')].map(x=>x.textContent)]});
                  }""", [ins, modo, ac]):
                    raiz = pc(titulo.strip('m')); assert raiz == (pc(t.strip('m')) + tr) % 12 and len(cifras) == 7, (ins, modo, t, cifras)
                    for g, c in enumerate(cifras):
                        nota, tipo = re.fullmatch(r'([A-G](?:##|bb|#|b)?)(.*)', c).groups()
                        esperado = [(raiz + iv[(g+q) % 7]) % 12 for q in range(0, 7 if ac == 'tetrade' else 5, 2)]
                        if (modo, ac, g) == ('melodica', 'tetrade', 0): esperado[3] = (raiz + 9) % 12   # a tônica da melódica é m6
                        assert [(pc(nota)+x) % 12 for x in tabela[tipo]] == esperado, (ins, modo, titulo, g+1, c); n += 1
    assert n == 17*4*2*12*7 and not e, (n, e); b.close()
