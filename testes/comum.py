"""O que todos os testes usam: servidor local, navegador e teoria básica para conferir a partitura."""
import atexit, os, re, shutil, sys, tempfile, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

# SORTOM_PASTA permite testar uma cópia do app em outra pasta
PASTA = os.environ.get('SORTOM_PASTA') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Servidor(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


_srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Servidor, directory=PASTA))
threading.Thread(target=_srv.serve_forever, daemon=True).start()
U = f'http://localhost:{_srv.server_port}/'

# Fotos e arquivos temporários. Com SORTOM_FOTOS=pasta, as fotos das telas ficam guardadas lá
R = os.environ.get('SORTOM_FOTOS')
if R:
    os.makedirs(R, exist_ok=True)
else:
    R = tempfile.mkdtemp(prefix='sortom-')
    atexit.register(shutil.rmtree, R, ignore_errors=True)
R = os.path.join(R, '')


def chrome(*args):
    """Opções do navegador. Só enxerga o próprio computador: nenhum teste chega à planilha de feedback do dono."""
    exe = os.environ.get('CHROME') or next(filter(None, map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser'))), None)
    o = dict(args=['--no-sandbox', '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost', *args])
    if exe: o['executable_path'] = exe
    return o


# As opções de ordem, tom e instrumento ficam numa gaveta fechada; nos testes, ela já abre ao carregar
from playwright.sync_api import Page
def _com_gaveta(original):
    def f(self, *a, **k):
        r = original(self, *a, **k)
        self.evaluate("document.getElementById('gaveta')&&(document.getElementById('gaveta').open=true)")
        return r
    return f
goto_puro = Page.goto
Page.goto, Page.reload = _com_gaveta(Page.goto), _com_gaveta(Page.reload)


# Leitura da partitura desenhada
P = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); LT = 'CDEFGAB'
pc = lambda n: (P[n[0]] + n.count('#') - n[1:].count('b')) % 12
SC = dict(maior=[0,2,4,5,7,9,11], natural=[0,2,3,5,7,8,10], harmonica=[0,2,3,5,7,8,11], melodica=[0,2,3,5,7,9,11])
BASE = dict(sol=30, sol8=30, fa=18, do=24); REFY = dict(sol=30, sol8=30, fa=10, do=20); AV = dict(bb=-2, b=-1, n=0, s=1, x=2)


def le_serie(svg):
    """Notas de uma pauta sem armadura; o acidente vale até o fim do compasso. Devolve também os apertos."""
    u = [(a, float(x), float(y)) for a, x, y in re.findall(r'href="#g-(\w+)" x="([\d.-]+)" y="([\d.-]+)"', svg)]
    b = BASE[u[0][0]]; out = []; st = {}; bx = []; i = 1; assert u[i][0] == 'preta'
    while i < len(u):
        n, x, y = u[i]; assert n == 'preta'; g = b + (40 - y) / 5; ac = st.get(g, 0); i += 1; l = x
        if i < len(u) and u[i][0] in AV and u[i][2] == y: ac = AV[u[i][0]]; l = u[i][1]; i += 1
        st[g] = ac; bx.append((l, x + 11.8)); out.append(12*(int(g)//7+1) + P[LT[int(g)%7]] + ac)
    return out, sum(q[0] < p[1]-1 for p, q in zip(bx, bx[1:]))


def paralela(a, d, tens):
    """Oitavas nunca; quintas só se a chegada tem tensão (classes de altura em tens) ou se as duas vozes descem meio tom"""
    for x in range(len(a)):
        for y in range(x+1, len(a)):
            q = (a[y]-a[x]) % 12
            if a[x] == d[x] or q != (d[y]-d[x]) % 12 or q not in (0, 7): continue
            if q == 7 and ({d[x] % 12, d[y] % 12} & tens or (d[x]-a[x] == d[y]-a[y] == -1)): continue
            return True
    return False
