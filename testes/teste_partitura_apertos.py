"""Nenhum símbolo do Cm6 (tônica da melódica) encosta nos vizinhos, em todos os tons e instrumentos."""
from comum import *

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); pg = b.new_page(viewport=dict(width=390, height=844), locale='pt-BR')
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura')
    pg.click('[data-grupo=tipo] [data-valor=menor]'); pg.click('[data-valor=melodica]'); pg.click('[data-valor=escolhido]'); pg.click('#principal')
    assert pg.evaluate('somAtual[0]') == [60, 63, 67, 69]   # C Eb G A
    ruins = pg.evaluate("""()=>{let ruins=[];
      for(const ins of Object.keys(INSTRUMENTOS)) for(let k=0;k<12;k++){
        escolha.instrumento=ins; aplicar(); ordemAtual=[listaAtual[k]]; posicao=0; tela='estudo'; desenhar();
        let cols=[...document.querySelectorAll('.coluna')];
        let us=[...document.querySelectorAll('#pauta use')].map(u=>({c:cols.indexOf(u.closest('.coluna')),r:u.getBBox()}));
        us.forEach((a,i)=>us.slice(i+1).forEach(b=>{
          if(a.c===b.c||(a.c!==0&&b.c!==0)) return;
          let A=a.r,B=b.r;
          if(Math.min(A.x+A.width,B.x+B.width)-Math.max(A.x,B.x)>.6&&Math.min(A.y+A.height,B.y+B.height)-Math.max(A.y,B.y)>1) ruins.push([ins,el('tom').textContent]);
        }));
      }
      return ruins}""")
    assert not ruins, ruins[:6]; b.close()
