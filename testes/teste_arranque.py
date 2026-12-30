"""Abre na hora com internet ruim ou sem internet, atualiza por trás, e a abertura não encurta em celular lento."""
import json, time
from comum import *

atraso = {'s': 0}; versao = {'n': 'A'}; pedidos = []
antigo = """const C='sorteador-v2';self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','./index.html'])));self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));self.addEventListener('fetch',e=>e.respondWith(fetch(e.request).then(r=>{let k=r.clone();caches.open(C).then(c=>c.put(e.request,k));return r})))"""


class Lento(Servidor):
    velho = False
    def do_GET(self):
        pedidos.append(self.path); time.sleep(atraso['s']); nome = self.path.split('?')[0]
        if nome in ('/', '/index.html', '/sw.js'):
            t = open(PASTA + ('/sw.js' if nome == '/sw.js' else '/index.html')).read()
            if nome == '/sw.js' and Lento.velho: t = antigo
            if nome != '/sw.js': t = t.replace('<title>', f'<meta name="versao" content="{versao["n"]}"><title>', 1)
            t = t.encode(); self.send_response(200); self.send_header('Content-Type', 'text/javascript' if nome == '/sw.js' else 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(t))); self.end_headers()
            try: self.wfile.write(t)
            except OSError: pass
        else: super().do_GET()


srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Lento, directory=PASTA)); threading.Thread(target=srv.serve_forever, daemon=True).start(); L = f'http://localhost:{srv.server_port}/'
ver = lambda pg: pg.get_attribute('meta[name=versao]', 'content')
def abre(pg, url=L):
    i = time.time(); goto_puro(pg, url, wait_until='commit'); pg.wait_for_selector('#dado polygon', state='attached'); return time.time()-i
def pronto(pg, cache='sorteador-v4'):
    pg.wait_for_function("c=>navigator.serviceWorker.controller&&caches.has(c)", arg=cache); pg.wait_for_timeout(400)

with sync_playwright() as p:
    b = p.chromium.launch(**chrome())
    for comeca in ('novo', 'velho'):   # quem instala agora e quem já tem a versão antiga
        Lento.velho = comeca == 'velho'; atraso['s'] = 0; versao['n'] = 'A'; cx = b.new_context(locale='pt-BR'); pg = cx.new_page(); e = []; pg.on('pageerror', lambda x: e.append(str(x)))
        abre(pg)
        if comeca == 'velho':
            pronto(pg, 'sorteador-v2'); pg.evaluate("caches.open('mustimer-v7').then(c=>c.put('/mustimer/',new Response('x')))"); Lento.velho = False; abre(pg); pg.wait_for_timeout(300)
            pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
        pronto(pg); abre(pg); pg.wait_for_timeout(500); pg.wait_for_function("async()=>!(await caches.has('sorteador-v2'))"); nomes = pg.evaluate("caches.keys()"); assert 'sorteador-v2' not in nomes and (comeca == 'novo' or 'mustimer-v7' in nomes), nomes
        # Internet péssima: cada pedido leva 6 s, e mesmo assim abre na hora
        versao['n'] = 'B'; atraso['s'] = 6; t = abre(pg); assert t < 2 and ver(pg) == 'A', (comeca, t, ver(pg))
        atraso['s'] = 0; pg.wait_for_timeout(6500); abre(pg); assert ver(pg) == 'B', 'a versão nova aparece na abertura seguinte'
        # Endereços com parâmetro ou index.html usam a mesma cópia; o resto do endereço não passa por ela
        assert abre(pg, L+'?utm=1') < 2 and abre(pg, L+'index.html') < 2; pg.wait_for_timeout(500)
        assert pg.evaluate("caches.open('sorteador-v4').then(c=>c.keys()).then(k=>k.length)") == 5; assert pg.evaluate("fetch('./naoexiste.txt').then(r=>r.status)") == 404
        cx.set_offline(True); assert abre(pg) < 2 and ver(pg) == 'B'; pg.wait_for_timeout(300); assert pg.locator('#principal').count() == 1 and not e, e; cx.close()

    # A abertura já vem desenhada no HTML, igual ao primeiro quadro do giro
    html = open(PASTA+'/index.html').read(); assert html.index('id="dado"') < html.index('<polygon') < html.index('<script>')
    pg = b.new_page(); pg.add_init_script("window.quadros=[];{let r=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>r(t=>{quadros.push(t);f(t)})}")
    c = pg.context.new_cdp_session(pg); c.send('Emulation.setCPUThrottlingRate', {'rate': 10}); goto_puro(pg, U)
    # Celular lento, com um engasgo de 1,5 s no meio: o dado ainda gira o tempo todo, em vez de pular para o fim
    pg.evaluate("setTimeout(()=>{let t=performance.now();while(performance.now()-t<1500);},300)"); pg.wait_for_selector('#abertura', state='detached', timeout=20000)
    q = pg.evaluate('quadros'); util = sum(min(50, y-x) for x, y in zip(q, q[1:])); assert util > 1250 and q[-1]-q[0] > 2000, (util, q[-1]-q[0])
    b.close()
