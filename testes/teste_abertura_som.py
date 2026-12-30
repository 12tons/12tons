"""Som da abertura: toca se o navegador deixar, junto com o giro; se não, gira em silêncio. Pular para o som."""
from comum import *

ESPIA = """window.sons=[];window.fechou=0;{let s=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(q){let c=this.context;sons.push({d:this.buffer.duration,q,c});return s.call(this,q)};
let f=AudioContext.prototype.close;AudioContext.prototype.close=function(){fechou++;return f.call(this)}}
window.poses=[];addEventListener('DOMContentLoaded',()=>{(function v(){let l=document.querySelector('#dado .frente');if(l){let s=sons[0];poses.push([performance.now(),s?s.c.currentTime-s.q:null,l.style.display+(l.querySelector('polygon')||{getAttribute(){}}).getAttribute('points')])}requestAnimationFrame(v)})()})"""

# Como o Chrome faz quando a pessoa ainda não tocou na tela: o pedido fica pendente até um toque
BLOQUEIO = ";{let r=AudioContext.prototype.resume;AudioContext.prototype.resume=function(){return navigator.userActivation.hasBeenActive?r.call(this):new Promise(()=>{})}}"

with sync_playwright() as p:
    e = []
    b = p.chromium.launch(**chrome('--autoplay-policy=no-user-gesture-required'))
    for soa in (True, False):
        def novo(**k):
            pg = b.new_context(locale='pt-BR', viewport=dict(width=390, height=844), **k).new_page(); pg.on('pageerror', lambda x: e.append(str(x))); pg.add_init_script(ESPIA + BLOQUEIO*(not soa)); return pg
        for k in ({}, {'reduced_motion': 'reduce'}):
            pg = novo(**k); goto_puro(pg, U); pg.wait_for_selector('#abertura', state='detached', timeout=6000); pg.wait_for_timeout(200)
            sons = pg.evaluate('sons.map(s=>s.d)'); assert len(sons) == (1 if soa else 0) and all(1 < d < 1.2 for d in sons), (soa, k, sons)
            assert pg.evaluate('fechou') == 1, 'o som é encerrado'
            q = pg.evaluate('poses'); mudou = [x for x, y in zip(q[1:], q) if x[2] != y[2]]
            if k: assert len(mudou) <= 1, 'movimento reduzido: parado'
            else:
                assert len(mudou) > 20 and q[-1][2] == q[0][2] or len({x[2] for x in q}) > 20
                if soa: assert .8 < mudou[-1][1] < 1.25, ('o giro termina com o som', mudou[-1][1])
        # Pular com um toque para o som; o link de instalação não toca nada
        pg = novo(); goto_puro(pg, U); pg.wait_for_timeout(500); pg.click('#abertura'); pg.wait_for_timeout(300); assert pg.evaluate('fechou') == 1 and pg.locator('#abertura').count() == 0
        pg = novo(); goto_puro(pg, U+'#instalar'); pg.wait_for_timeout(1200); assert pg.evaluate('sons.length') == 0
        # Depois da abertura, o som do estudo continua funcionando
        pg = novo(); goto_puro(pg, U); pg.click('#abertura'); pg.click('#guiaPular'); pg.click('#principal'); pg.click('#escutar'); pg.wait_for_timeout(300); assert pg.evaluate("audio.state") == 'running'
    b.close()
    assert not e, e
