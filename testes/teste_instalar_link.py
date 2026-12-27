"""Endereço com #instalar: janela de instalação direto, no idioma certo, sem guia. Dentro do app instalado, ignora."""
from comum import *

UA = dict(iphone='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1',
          android='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36',
          firefox='Mozilla/5.0 (X11; Linux x86_64; rv:143.0) Gecko/20100101 Firefox/143.0', pc=None)
APP = "{let m=window.matchMedia.bind(window);window.matchMedia=q=>q.includes('standalone')?{matches:true,addEventListener(){},addListener(){}}:m(q)}"
OFERTA = "()=>{let e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{window.pediu=(window.pediu||0)+1};dispatchEvent(e)}"

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    def novo(lingua='pt-BR', ua='android', init=None, w=390):
        cx = b.new_context(viewport=dict(width=w, height=800), locale=lingua, **(dict(user_agent=UA[ua]) if UA[ua] else {})); pg = cx.new_page(); pg.on('pageerror', lambda x: e.append(str(x)))
        if init: pg.add_init_script(init)
        return pg
    v = lambda pg, x: pg.locator(x).is_visible()
    # Os 6 idiomas, em cada navegador
    for lingua, titulo in (('pt-BR', 'Instalar o SorTom'), ('en-US', 'Install SorTom'), ('es-AR', 'Instalar SorTom'), ('de-DE', 'SorTom installieren'), ('fr-FR', 'Installer SorTom'), ('it-IT', 'Installa SorTom')):
        for ua in UA:
            pg = novo(lingua, ua, w=320); goto_puro(pg, U+'#instalar'); pg.wait_for_timeout(100)
            assert v(pg, '#ajuda') and pg.inner_text('#ajudaTitulo') == titulo and len(pg.inner_text('#ajudaTexto')) > 20, (lingua, ua, pg.inner_text('#ajudaTitulo'))
            assert not v(pg, '#guia') and pg.locator('#abertura').count() == 0 and pg.url == U and pg.evaluate('document.documentElement.scrollWidth') == 320, (lingua, ua, pg.url)
            if lingua == 'pt-BR': pg.screenshot(path=R+f'instalar_{ua}.png')
            pg.context.close()
    # O navegador oferece a instalação depois: aparece "Instalar agora", e só o toque instala
    pg = novo(); goto_puro(pg, U+'#instalar'); assert not v(pg, '#instalarAgora'); pg.evaluate(OFERTA); assert v(pg, '#instalarAgora') and pg.evaluate('window.pediu') is None; pg.screenshot(path=R+'instalar_agora.png')
    pg.click('#instalarAgora'); assert pg.evaluate('window.pediu') == 1 and not v(pg, '#ajuda')
    # Fechar deixa o app pronto, sem guia por cima; na visita seguinte, o guia volta como sempre
    pg = novo(); goto_puro(pg, U+'#INSTALAR'); pg.click('#ajuda form button'); assert not v(pg, '#guia') and v(pg, '#principal'); pg.click('#principal'); assert v(pg, '#estudo')
    goto_puro(pg, U); pg.click('#abertura'); assert v(pg, '#guia') and not v(pg, '#ajuda')
    # Com o app já aberto na aba: fecha o guia e outras janelas; se a oferta já chegou, mostra o botão em vez de instalar sozinho
    pg.evaluate(OFERTA); pg.evaluate("location.hash='#instalar'"); pg.wait_for_timeout(100); assert v(pg, '#ajuda') and v(pg, '#instalarAgora') and not v(pg, '#guia') and pg.evaluate('window.pediu') is None and pg.url == U
    # Idioma escolhido antes vale mais que o do aparelho
    pg.evaluate("document.querySelector('#app [data-idioma=fr]').click()"); goto_puro(pg, 'about:blank'); goto_puro(pg, U+'#instalar'); assert pg.inner_text('#ajudaTitulo') == 'Installer SorTom'
    # Dentro do app instalado: ignora, com abertura e guia normais
    pg = novo(init=APP); goto_puro(pg, U+'#instalar'); assert pg.locator('#abertura').count() == 1 and pg.url == U; pg.click('#abertura'); assert v(pg, '#guia') and not v(pg, '#ajuda')
    pg.evaluate("location.hash='#instalar'"); pg.wait_for_timeout(100); assert not v(pg, '#ajuda') and pg.url == U
    # Links de coleções continuam; logo do rodapé leva à página da marca
    pg = novo(); goto_puro(pg, U+'#colecoes=e037.Tri'); pg.click('#abertura'); pg.wait_for_timeout(100); assert v(pg, '#entrada') and not v(pg, '#ajuda')
    a = pg.locator('a.marca'); assert a.get_attribute('href') == 'https://12tons.github.io' and a.get_attribute('target') == '_blank' and a.inner_text().strip() == '12tons' and a.bounding_box()['height'] >= 44, a.bounding_box()
    pg.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close());el('guiaX').click();scrollTo(0,9e9)"); pg.wait_for_timeout(200); pg.screenshot(path=R+'rodape.png')
    assert not e, e; b.close()
