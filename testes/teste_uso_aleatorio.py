"""Uso aleatório: toca em tudo, em vários idiomas e larguras, procurando erros. Mais rodadas: teste_uso_aleatorio.py 0 40"""
import random, sys
from comum import *
from collections import Counter

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); tudo=Counter()
    for sem in range(*map(int, sys.argv[1:3] or (0, 8))):
        random.seed(sem); w=random.choice([320,360,390,768]); cx=b.new_context(viewport=dict(width=w,height=random.choice([568,740,844])),locale=random.choice(['pt-BR','en','es','de','fr','it']),accept_downloads=True); pg=cx.new_page(); e=[]; pasta=[]
        pg.on('pageerror',lambda x:e.append((x.stack or str(x))[:300])); pg.on('dialog',lambda d:d.dismiss()); pg.add_init_script("window.open=()=>null;navigator.share=async()=>{}")
        pg.goto(U); pg.click('#abertura')
        for i in range(260):
            r=random.random()
            if r<.03: pg.goto(U); pg.evaluate("document.getElementById('abertura')&&document.getElementById('abertura').click()"); pasta.append('reabrir')
            elif r<.07: 
                pasta.append('voltar')
                try: pg.evaluate("history.state&&history.back()")
                except Exception: pass
                pg.wait_for_timeout(60)
                if not pg.url.startswith(U): pg.goto(U); pg.evaluate("document.getElementById('abertura')&&document.getElementById('abertura').click()")
            else:
                x=pg.evaluate("""r=>{let topo=document.querySelector('dialog[open]')||(el('guia')&&!el('guia').hidden?el('guia'):document.body);
                  let l=[...topo.querySelectorAll('button,select,input[type=checkbox]')].filter(x=>x.offsetParent&&!x.disabled&&!['fbEnviar'].includes(x.id)&&!(x.id==='evApagar'&&r>.2));
                  if(!l.length) return 'nada'; let x=l[Math.floor(r*l.length)];
                  if(x.tagName==='SELECT'){ let o=x.options; if(o.length){x.selectedIndex=Math.floor(r*977%o.length); x.dispatchEvent(new Event('change',{bubbles:true}))} } else x.click();
                  return (x.id||((x.closest('[id]')||{}).id||x.parentNode?.className)+':'+(x.dataset.valor||x.dataset.n||x.textContent.slice(0,12)))}""",random.random()); pasta.append(x)
            if i%4==0:
                z=pg.evaluate("[document.documentElement.scrollWidth>innerWidth, /undefined|NaN|\\{[a-z]\\}/.test(document.body.innerText), !document.querySelector('dialog[open]')&&el('guia').hidden&&[...document.querySelectorAll('#app button')].filter(x=>x.offsetParent).length<5]")
                if any(z): e.append(f'visual {z} w={w}')
            if e: break
        if e: tudo[e[0][:260]]+=1; print(sem,i,e[0][:300],pasta[-6:])
        cx.close(); print(".",end="",flush=True)
    print("rodadas",sem+1,"fim",tudo.most_common(5)); assert not tudo; b.close()
