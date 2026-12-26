"""Partitura de acordes, arpejos e escalas maiores e menores: todos os tons, graus e instrumentos."""
import re
from comum import *
pc=lambda n:(P[n[0]]+n.count('#')-n[1:].count('b'))%12
def lepauta(svg):
    """le a pauta so pelo desenho: posicao das cabecas, armadura e acidentes"""
    u=[(a,float(x),float(y)) for a,x,y in re.findall(r'href="#g-(\w+)" x="([\d.-]+)" y="([\d.-]+)"',svg)]
    clef,_,ry=u[0]; assert ry==REFY[clef]; b=BASE[clef]; g=lambda y:b+(40-y)/5
    ks={}; i=1
    while u[i][0] in('s','b') : ks[g(u[i][2])%7]=AV[u[i][0]]; i+=1
    out=[]
    while i<len(u):
        n,x,y=u[i]; assert n in('semibreve','preta'),n; st=g(y); assert st==int(st); ac=ks.get(st%7,0); i+=1
        if i<len(u) and u[i][0] in AV and u[i][2]==y: ac=AV[u[i][0]]; i+=1
        out.append((round(x,1),12*(int(st)//7+1)+P[LT[int(st)%7]]+ac))
    return len(ks)*(1 if 1 in ks.values() else -1),out
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
    # estado salvo pela versao publicada continua valendo
    pg.goto(U); pg.evaluate("""localStorage.setItem('sorteador_estado_v1',JSON.stringify({escolha:{acorde:'triade',tipo:'maior',menor:'natural',inicio:'sorteado',tom:0,modo:'quintas'},ordem:['D','A','E','B','F#','Db','Ab','Eb','Bb','F','C','G'],posicao:2,restantes:['C']}))"""); pg.reload(); pg.click('#abertura'); pg.click('#retomarBotao'); assert pg.inner_text('#tom')=='E'; print('estado antigo ok')
    INS=pg.evaluate('INSTRUMENTOS'); n=0; rng={}
    for ins,(clef,tr,mn) in INS.items():
        for sc,iv in SC.items():
            for forma in('acordes','arpejos','escalas'):
                for ac in('triade','tetrade'):
                    if forma=='escalas' and ac=='triade': continue
                    res=pg.evaluate("""([ins,sc,forma,ac])=>{Object.assign(escolha,{instrumento:ins,forma,acorde:ac,tipo:sc==='maior'?'maior':'menor'});if(sc!=='maior')escolha.menor=sc;aplicar();let o=[];
                      for(const t of (sc==='maior'?ciclo:cicloMenor)) for(let g=0;g<(forma==='acordes'?1:7);g++){ordemAtual=[t];posicao=0;escolha.grau=g;(tela='estudo',desenhar());o.push([t,g,el('tom').textContent,document.getElementById('pauta').innerHTML,document.getElementById('pauta').getAttribute('viewBox')])}return o}""",[ins,sc,forma,ac])
                    assert len({x[4] for x in res})==1
                    for t,g,w,svg,vb in res:
                        assert pc(w.strip('m'))==(pc(t.strip('m'))+tr)%12
                        partes=[lepauta(q) for q in svg.split('<g transform')[1:]]; ks=partes[0][0]; assert all(q[0]==ks for q in partes); notes=sum((q[1] for q in partes),[]); root=pc(w.strip('m'))
                        rel=root if sc=='maior' else (root+3)%12
                        assert (ks*7)%12==rel,(w,ks)
                        step=[0,2,4] if ac=='triade' else [0,2,4,6]
                        grau=lambda k:([0,2,4,5] if k==0 else [0,2,3,6] if k==3 and forma=='acordes' else [0,2,5,6] if k==4 and forma=='acordes' else step) if (sc,ac)==('melodica','tetrade') else step   # tonica m6; no IV e no V soa a tensao
                        col={}
                        for x,m in notes: col.setdefault(x,[]).append(m)
                        y0,yh=float(vb.split()[1]),float(vb.split()[3])/len(partes)
                        for y in re.findall(r'href="#g-(?:semibreve|preta)" x="[\d.-]+" y="([\d.-]+)"',svg): assert y0+5<=float(y)<=y0+yh-20,(ins,w,y,vb)
                        if forma=='acordes':
                            assert len(notes)==7*len(step)
                            for k in range(7):
                                c=[m for _,m in notes[k*len(step):(k+1)*len(step)]]; assert c==sorted(c) and [m%12 for m in c]==[(root+iv[(k+q)%7])%12 for q in grau(k)] and c[-1]-c[0]<12
                        else:
                            m=[v for _,v in notes]; idx=step if forma=='arpejos' else range(7)
                            assert [v%12 for v in m[:-1]]==[(root+iv[(g+q)%7])%12 for q in (grau(g) if forma=='arpejos' else idx)] and m[-1]-m[0]==12 and m==sorted(m) and mn<=m[0]<mn+12,(ins,w,g,m)
                            rng.setdefault(ins,[]).extend(m)
                        n+=1
    assert n==18768,n; print({k:(min(v),max(v)) for k,v in rng.items()})
    c=lambda g,v:pg.evaluate("([g,v])=>document.querySelector(`[data-grupo=${g}] [data-valor=${v}]`).click()",[g,v])
    for w,h in((320,568),(390,844),(1280,900)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]
        for l in('pt','en','es','de','fr','it'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()",l)
            for f in('acordes','arpejos','escalas'):
                c('forma',f); pg.evaluate("el('opcoes').hidden=false")
                bad+=pg.evaluate("[...document.querySelectorAll('.seg button,#campo li,#campo button,.acoes button')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+1||e.offsetHeight>75)).map(e=>e.innerText)"); assert 'undefined' not in pg.inner_text('body')
            pg.evaluate("el('opcoes').hidden=true;scrollTo(0,0)"); pg.click('#abrirGuia')
            for i in range(4):
                hh=pg.evaluate("[document.querySelector('.guia-cartao').offsetHeight,document.querySelector('.guia-caixa').offsetHeight]")
                if hh[1]>h and h>=640:   # em telas menores o guia rola
                    bad.append(f'{l}{i}{hh}')
                pg.click('#guiaAvancar')
        assert not bad and pg.evaluate("document.documentElement.scrollWidth")==w,(w,bad[:8])
    assert not errs,errs; b.close()
