"""Gaveta de ordem, tom inicial e instrumento: fechada ao abrir, com resumo certo em todos os idiomas."""
from comum import *

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); pg = b.new_page(viewport=dict(width=390, height=844), locale='pt-BR'); e = []; pg.on('pageerror', lambda x: e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); goto_puro(pg, U); pg.click('#abertura'); v = lambda x: pg.locator(x).is_visible(); r = lambda: pg.inner_text('#gavetaResumo')
    assert not v('#instrumento') and not v('#tons') and r() == 'Quintas • Tom inicial sorteado • Piano / teclado'
    pg.click('#gaveta summary'); assert v('#instrumento'); pg.click('[data-valor=escolhido]'); pg.click('[data-tom="9"]'); pg.click('[data-valor=cromaticoAsc]'); pg.select_option('#instrumento', 'saxMib')
    assert r() == 'Crom. ↑ • A partir de F# • Sax alto ou barítono (Mi♭)', r()
    pg.click('#gaveta summary'); assert not v('#instrumento'); pg.click('#principal'); assert pg.inner_text('#tom') == 'F#'
    pg.click('#voltarOpcoes')
    for w in (320, 390):
        pg.set_viewport_size(dict(width=w, height=740))
        for l in ('en', 'es', 'de', 'fr', 'it', 'pt'):
            pg.click(f'#app [data-idioma={l}]'); assert pg.evaluate("document.documentElement.scrollWidth") == w and 'undefined' not in r(), (w, l, r())
    assert not e, e; b.close()
