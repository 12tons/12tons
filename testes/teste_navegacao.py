"""Ida e volta entre opções e estudo, inclusive pelo botão voltar do celular."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura')
    vis=lambda i:pg.locator(i).is_visible(); W=lambda:pg.wait_for_timeout(350)
    # o caso relatado: acordes + Barry Harris, volta, troca para escalas, continua no mesmo tom
    pg.click('[data-valor=barry]'); pg.click('#principal'); pg.click('#principal'); t=pg.inner_text('#tom'); W(); pg.screenshot(path=R+'v1.png')
    pg.click('#voltarOpcoes'); W(); assert vis('#opcoes') and not vis('#estudo') and pg.inner_text('#principal')=='Continuar'; pg.click('[data-valor=escalas]'); W(); pg.screenshot(path=R+'v2.png'); assert vis('#opcoes')
    pg.click('#principal'); W(); assert pg.inner_text('#tom')==t and '2 de 12' in pg.inner_text('#posicao') and 'diminuta' in pg.inner_text('#tituloPauta'); pg.screenshot(path=R+'v3.png')
    # voltar do celular
    pg.go_back(); W(); assert vis('#opcoes') and pg.url==U; pg.click('#principal'); W(); assert vis('#estudo')
    for _ in range(3): pg.click('#voltarOpcoes'); W(); assert vis('#opcoes'); pg.click('#principal'); W(); assert vis('#estudo')
    # trocar tonalidades zera o ciclo; nova ordem
    pg.click('#voltarOpcoes'); W(); pg.click('#novaOrdem'); W(); assert '1 de 12' in pg.inner_text('#posicao'); pg.click('#voltarOpcoes'); W(); pg.click('[data-valor=menor][data-t=menorTom]'); assert pg.inner_text('#principal')=='Sortear' and not vis('#novaOrdem')
    pg.click('#principal'); W(); t=pg.inner_text('#tom'); pg.reload(); pg.click('#abertura'); pg.click('#retomarBotao'); assert pg.inner_text('#tom')==t; pg.go_back(); W(); assert vis('#opcoes'),'back apos reabrir'; pg.click('#principal'); W(); assert pg.inner_text('#tom')==t
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h))
        for l in('pt','en','es','de','fr','it'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()",l); x=pg.evaluate("[el('voltarOpcoes').offsetHeight,document.documentElement.scrollWidth]"); assert x[0]<100 and x[1]==w,(l,x)
    assert not errs,errs; b.close()
