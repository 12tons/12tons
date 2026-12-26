"""Roda os testes do SorTom.   python3 testes/rodar.py [parte do nome...]"""
import glob, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

aqui = os.path.dirname(os.path.abspath(__file__))
todos = sorted(os.path.basename(f) for f in glob.glob(os.path.join(aqui, 'teste_*.py')))
quais = [t for t in todos if not sys.argv[1:] or any(a in t for a in sys.argv[1:])]
if not quais: sys.exit('Nenhum teste com esse nome.')


def roda(t):
    i = time.time()
    try:
        r = subprocess.run([sys.executable, os.path.join(aqui, t)], capture_output=True, text=True, timeout=300)
        return t, r.returncode == 0, r.stdout + r.stderr, time.time() - i
    except subprocess.TimeoutExpired:
        return t, False, 'passou de 5 minutos', time.time() - i


ruins = 0
with ThreadPoolExecutor(2) as ex:
    for t, ok, saida, s in ex.map(roda, quais):
        print(('passou ' if ok else 'FALHOU '), t[6:-3], f'({s:.0f} s)', flush=True)
        if not ok: ruins += 1; print(saida[-2500:])
print(f'\n{len(quais)-ruins} de {len(quais)} passaram')
sys.exit(ruins > 0)
