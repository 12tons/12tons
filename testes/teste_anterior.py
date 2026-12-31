"""Botão Anterior ao lado do principal: desfaz um toque a mais, inclusive no último tom do ciclo."""
from comum import *

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    for w, h in ((320, 568), (360, 740), (390, 844), (820, 1180), (1180, 820)):
        cx = b.new_context(viewport=dict(width=w, height=h), locale='pt-BR'); pg = cx.new_page(); pg.on('pageerror', lambda x: e.append(str(x)))
        pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.wait_for_selector('#abertura', state='detached')
        tom = lambda: (pg.inner_text('#tom'), pg.inner_text('#posicao'))
        assert not pg.locator('#anterior').is_visible(), 'fora do estudo, não aparece'
        preso = lambda: pg.evaluate("(()=>{scrollTo(0,0);let q=el('principal').getBoundingClientRect();return q.bottom<=innerHeight&&q.top>0})()")
        assert preso(), 'o botão principal fica sempre à vista'
        pg.click('#principal'); assert pg.locator('#anterior').is_visible() and pg.locator('#anterior').is_disabled()
        a = tom(); pg.click('#principal'); c = tom(); pg.click('#principal'); d = tom(); assert len({a, c, d}) == 3
        # O caso relatado: dois toques, volta um, segue
        pg.click('#anterior'); assert tom() == c; pg.click('#principal'); assert tom() == d
        while '12 de 12' not in tom()[1]: pg.click('#principal')
        # Dois toques perto do fim: abriu outro ciclo sem querer
        ult = tom(); pg.click('#principal'); novo = tom(); assert '1 de 12' in novo[1]
        ordem = pg.evaluate('ordemAtual.join()'); pg.click('#anterior'); assert tom() == ult and 'Próxima' in pg.inner_text('#principal')
        pg.click('#anterior'); pg.click('#principal'); assert tom() == ult
        pg.click('#principal'); assert tom() == novo and pg.evaluate('ordemAtual.join()') == ordem
        # Outra ordem no meio do ciclo também se desfaz
        for _ in range(3): pg.click('#principal')
        meio = tom(); pg.click('#nova'); assert '1 de 12' in tom()[1]; pg.click('#anterior'); assert tom() == meio
        # Voltar às opções esquece o ciclo de antes
        pg.click('#nova'); pg.click('#voltarOpcoes'); assert not pg.locator('#anterior').is_visible(); pg.click('#principal'); assert pg.locator('#anterior').is_disabled()
        pg.click('#principal'); assert preso(); pg.wait_for_timeout(700); pg.screenshot(path=R+f'anterior-{w}.png')
        for l in ('pt', 'en', 'es', 'de', 'fr', 'it'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()", l)
            m = pg.evaluate("""()=>{let a=el('anterior'),b=el('principal'),A=a.getBoundingClientRect(),B=b.getBoundingClientRect();return [document.documentElement.scrollWidth,a.scrollWidth<=a.clientWidth,b.scrollWidth<=b.clientWidth,A.right<B.left,Math.abs(A.height-B.height)<1,A.height,A.width]}""")
            assert m[0] == w and all(m[1:5]) and m[5] >= 48 and m[5] < 80, (w, l, m)
        cx.close()
    assert not e, e; b.close()
