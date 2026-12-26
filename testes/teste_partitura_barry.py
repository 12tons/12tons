"""Partitura das escalas de Barry Harris, também em acordes e arpejos."""
import re
from comum import *
def le(svg,mel):
    u=[(a,float(x),float(y)) for a,x,y in re.findall(r'href="#g-(\w+)" x="([\d.-]+)" y="([\d.-]+)"',svg)]
    b=BASE[u[0][0]]; g=lambda y:b+(40-y)/5; ks={}; i=1
    while u[i][0] in('s','b'): ks[g(u[i][2])%7]=AV[u[i][0]]; i+=1
    out=[]; st={}; bx=[]
    while i<len(u):
        n,x,y=u[i]; assert n==('preta' if mel else 'semibreve'); H=11.8 if mel else 16.9; q=g(y); ac=st.get(q,ks.get(q%7,0)); i+=1; bx.append((x,x+H,y-5,y+5,x))
        if i<len(u) and u[i][0] in AV and u[i][2]==y:
            a=u[i][0]; ac=AV[a]; W=dict(bb=16.4,b=9,n=6.7,s=10,x=9.9)[a]; T_=dict(bb=(17.5,7),b=(17.6,7),n=(13.6,13.4),s=(14,13.9),x=(5.1,5))[a]; bx.append((u[i][1],u[i][1]+W,y-T_[0],y+T_[1],x)); i+=1
        if mel: st[q]=ac
        out.append((x,12*(int(q)//7+1)+P[LT[int(q)%7]]+ac))
    col=0
    for i,p in enumerate(bx):
        for q in bx[i+1:]:
            if min(p[1],q[1])-max(p[0],q[0])>.5 and min(p[3],q[3])-max(p[2],q[2])>1: col+=1
    return sum(ks.values()),out,col
IV=dict(maior=[0,2,4,5,7,8,9,11],menor=[0,2,3,5,7,8,9,11])
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura'); n=0; cols=[]; show={}
    for ins,(clef,tr,mn) in pg.evaluate('INSTRUMENTOS').items():
        for tp,iv in IV.items():
            for f in('acordes','arpejos','escalas'):
                res=pg.evaluate("""([ins,tp,f])=>{Object.assign(escolha,{instrumento:ins,forma:f,familia:'barry',tipo:tp});aplicar();let o=[];for(const t of listaAtual)for(let g=0;g<(f==='acordes'?1:8);g++){ordemAtual=[t];posicao=0;escolha.grau=g;(tela='estudo',desenhar());o.push([t,g,el('tom').textContent,el('pauta').innerHTML,el('pauta').getAttribute('viewBox'),[...document.querySelectorAll('#campo li span')].map(x=>x.textContent)])}return o}""",[ins,tp,f])
                assert len({x[4] for x in res})==1
                for t,g,w,svg,vb,cif in res:
                    root=pc(w.strip('m')); parts=svg.split('<g transform')[1:]; assert len(parts)==(2 if f=='acordes' else 1); L_=[le(q,f!='acordes') for q in parts]; ks=L_[0][0]; assert all(q[0]==ks for q in L_); nt=sum((q[1] for q in L_),[]); col=sum(q[2] for q in L_); n+=1
                    if col: cols.append((ins,f,w,g,col))
                    assert (ks*7)%12==(root if tp=='maior' else (root+3)%12) and len(cif)==8
                    y0,yh=float(vb.split()[1]),float(vb.split()[3])/len(parts)
                    for y in re.findall(r'href="#g-(?:preta|semibreve)" x="[\d.-]+" y="([\d.-]+)"',svg): assert y0+5<=float(y)<=y0+yh-20
                    m=[v for _,v in nt]; six={root,(root+iv[2])%12,(root+7)%12,(root+9)%12}
                    if f=='acordes':
                        for k in range(8):
                            c=m[k*4:k*4+4]; assert [v%12 for v in c]==[(root+iv[(k+q)%8])%12 for q in(0,2,4,6)] and c==sorted(c) and c[3]-c[0]<12
                            if k in(0,2,4,6): assert {v%12 for v in c}==six and cif[k].startswith(w+'6') and (k==0 or pc(cif[k].split('/')[1])==c[0]%12)
                            else: assert [y-x for x,y in zip(c,c[1:])]==[3,3,3] and cif[k][-1]=='°' and pc(cif[k][:-1])==c[0]%12
                        if ins=='piano': show[w]=' '.join(cif)
                    else:
                        idx=range(8) if f=='escalas' else (0,2,4,6)
                        assert [v%12 for v in m[:-1]]==[(root+iv[(g+q)%8])%12 for q in idx] and m[-1]-m[0]==12 and m==sorted(set(m)) and mn<=m[0]<mn+12
    assert n==6936 and not cols,(n,cols[:5]); print(show['C'],'|',show['Cm'],'|',show['Db'],'|',show['G#m'])
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]
        for l in('pt','en','es','de','fr','it'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()",l)
            for f in('acordes','arpejos','escalas'):
                for t in range(12):
                    pg.evaluate("([f,t])=>{Object.assign(escolha,{forma:f,familia:'barry',tipo:'menor'});aplicar();ordemAtual=[listaAtual[t]];posicao=0;(tela='estudo',desenhar());el('opcoes').hidden=false}",[f,t])
                    bad+=pg.evaluate("[...document.querySelectorAll('.seg button,#campo li,#campo button')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+1||e.offsetHeight>75)).map(e=>e.innerText)")
                assert 'undefined' not in pg.inner_text('body')
            if w==390:
                pg.click('#abrirGuia')
                for i in range(4):
                    if pg.evaluate("document.querySelector('.guia-caixa').offsetHeight")>h: bad.append(l+str(i))
                    pg.click('#guiaAvancar')
        assert not bad and pg.evaluate("document.documentElement.scrollWidth")==w,(w,bad[:8])
    assert not errs,errs; b.close()
