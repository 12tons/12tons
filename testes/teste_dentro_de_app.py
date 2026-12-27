"""Navegador embutido (Instagram e outros): explica como sair. Idioma vindo no link, pela página da marca."""
from comum import *

A = 'Mozilla/5.0 (Linux; Android 14; SM-A146M Build/UP1A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/140.0.0.0 Mobile Safari/537.36'
I = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148'
PRESOS = dict(insta_android=A+' Instagram 400.0.0.0 Android', insta_iphone=I+' Instagram 400.0.0.0 (iPhone16,1; iOS 18_0; pt_BR)', face_android=A+' [FB_IAB/FB4A;FBAV/500.0.0.0;]', face_iphone=I+' [FBAN/FBIOS;FBAV/500.0]', tiktok=I+' musical_ly_40.0 BytedanceWebview', generico_android=A, generico_iphone=I)
LIVRES = dict(chrome='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36', safari=I.replace('Mobile/15E148', 'Version/18.0 Mobile/15E148 Safari/604.1'),
              chrome_iphone=I.replace('Mobile/15E148', 'CriOS/140.0.0.0 Mobile/15E148 Safari/604.1'), mac='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15', firefox='Mozilla/5.0 (Android 14; Mobile; rv:143.0) Gecko/143.0 Firefox/143.0')
SAIDA = dict(pt='Abrir no Chrome', en='Open in Chrome', es='Abrir en Chrome', de='In Chrome öffnen', fr='Ouvrir dans Chrome', it='Apri in Chrome')

with sync_playwright() as p:
    b = p.chromium.launch(**chrome()); e = []
    def novo(ua, lingua='pt-BR', w=360):
        cx = b.new_context(viewport=dict(width=w, height=740), locale=lingua, user_agent=ua, permissions=['clipboard-read', 'clipboard-write']); pg = cx.new_page(); pg.on('pageerror', lambda x: e.append(str(x))); return pg
    v = lambda pg, x: pg.locator(x).is_visible()
    for nome, ua in PRESOS.items():
        ios = 'iPhone' in ua
        for l in SAIDA:
            pg = novo(ua, w=320); goto_puro(pg, U+f'?lang={l}#instalar'); t = pg.inner_text('#ajudaTexto')
            assert ('Safari' if ios else 'Chrome') in t and ('Chrome' if ios else 'Safari') not in t and '⋯' in t and '{' not in t and pg.inner_text('#ajudaEspera') == '', (nome, l, t)
            assert v(pg, '#abrirChrome') == (not ios) and v(pg, '#copiarLink') and pg.evaluate('document.documentElement.scrollWidth') == 320, (nome, l)
            if not ios: assert pg.inner_text('#abrirChrome') == SAIDA[l] and pg.get_attribute('#abrirChrome', 'href') == f'intent://12tons.github.io/12tons/?lang={l}#instalar#Intent;scheme=https;package=com.android.chrome;end'
            if nome.startswith('insta') and l == 'pt':
                pg.screenshot(path=R+nome+'.png'); pg.click('#copiarLink'); pg.wait_for_timeout(150); assert pg.evaluate('navigator.clipboard.readText()') == 'https://12tons.github.io/12tons/?lang=pt#instalar'
                pg.click('#ajuda form button'); pg.click('#conviteInstalar'); assert v(pg, '#copiarLink') and ('Safari' if ios else 'Chrome') in pg.inner_text('#ajudaTexto')   # pelo botão do app também
            pg.context.close()
    for nome, ua in LIVRES.items():
        pg = novo(ua); goto_puro(pg, U+'#instalar'); assert not v(pg, '#abrirChrome') and 'Instagram' not in pg.inner_text('#ajudaTexto'), nome; pg.context.close()

    # Idioma: escolhido no app > link > Mustimer > aparelho; some do endereço e fica para o app instalado
    lingua = lambda pg: pg.evaluate('idioma'); pg = novo(LIVRES['chrome'])
    goto_puro(pg, U+'?lang=es'); assert lingua(pg) == 'es' and pg.url == U and v(pg, '#guia'); goto_puro(pg, U); assert lingua(pg) == 'es'
    goto_puro(pg, U+'?lang=de&x=1#colecoes=e037.Tri'); assert lingua(pg) == 'es'; pg.evaluate("el('abertura').click()"); assert v(pg, '#entrada') and pg.url == U+'?x=1', pg.url
    pg.evaluate("document.querySelector('#app [data-idioma=it]').click()"); goto_puro(pg, U+'?lang=fr'); assert lingua(pg) == 'it'
    pg = novo(LIVRES['chrome']); goto_puro(pg, U+'manifest.json'); pg.evaluate("localStorage.setItem('mustimer_lang','en')"); goto_puro(pg, U); assert lingua(pg) == 'en'; goto_puro(pg, U+'?lang=fr'); assert lingua(pg) == 'fr'
    for ruim in ('xx', '', 'constructor', '<b>'):
        pg = novo(LIVRES['chrome'], 'de-DE'); goto_puro(pg, U+'?lang='+ruim); assert lingua(pg) == 'de' and pg.evaluate("localStorage.getItem('sorteador_lingua_v1')") is None, ruim
    assert not e, e; b.close()
