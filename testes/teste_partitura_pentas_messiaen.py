"""Partitura das pentatônicas e dos modos de Messiaen: notas, colisões e nomes."""
import re
from comum import *
# leitor que respeita acidente ate o fim do compasso
def le(svg):
    u=[(a,float(x),float(y)) for a,x,y in re.findall(r'href="#g-(\w+)" x="([\d.-]+)" y="([\d.-]+)"',svg)]
    clef=u[0][0]; b=BASE[clef]; g=lambda y:b+(40-y)/5; ks={}; i=1
    while u[i][0] in('s','b'): ks[g(u[i][2])%7]=AV[u[i][0]]; i+=1
    out=[]; st={}; xs=[]
    while i<len(u):
        n,x,y=u[i]; assert n=='preta'; q=g(y); ac=st.get(q,ks.get(q%7,0)); i+=1; left=x
        if i<len(u) and u[i][0] in AV and u[i][2]==y: ac=AV[u[i][0]]; left=u[i][1]; i+=1
        st[q]=ac; out.append(12*(int(q)//7+1)+P[LT[int(q)%7]]+ac); xs.append((left,x+11.8,y))
    for p,q in zip(xs,xs[1:]): assert q[0]>=p[1]-1.5,('colide',p,q)
    return (sum(ks.values())),out
PE=[[0,2,4,7,9],[0,3,5,7,10],[0,3,5,7,9],[0,2,4,7,10],[0,2,4,7,8],[0,2,3,7,8],[0,1,5,7,10]]; MI=[0,1,1,0,0,1,1]
ME={1:([2]*6,1),2:([1,2]*4,2),3:([2,1,1]*3,3),4:([1,1,3,1]*2,4),5:([1,4,1]*2,3),6:([2,2,1,1]*2,4),7:([1,1,1,2,1]*2,5)}
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura'); n=0
    INS=pg.evaluate('INSTRUMENTOS'); names={}
    for ins,(clef,tr,mn) in INS.items():
        for fam,ks in(('pentas',range(7)),('messiaen',range(1,8))):
            for k in ks:
                res=pg.evaluate("""([ins,fam,k])=>{Object.assign(escolha,{instrumento:ins,forma:'escalas',familia:fam});escolha[fam==='pentas'?'penta':'mess']=k;aplicar();let o=[];
                 for(const t of listaAtual)for(let g=0;g<7;g++){ordemAtual=[t];posicao=0;escolha.grau=g;(tela='estudo',desenhar());o.push([t,g,el('tom').textContent,el('pauta').innerHTML,el('pauta').getAttribute('viewBox'),document.querySelectorAll('#campo button').length,el('armadura').textContent,[...el('pauta').querySelectorAll('text')].map(x=>x.textContent)])}return o}""",[ins,fam,k])
                assert len({x[0] for x in res})==12 and len({x[4] for x in res})==1
                for t,g,w,svg,vb,cells,arm,txt in res:
                    root=pc(w); assert root==(pc(t.strip('m'))+tr)%12
                    if fam=='pentas': iv=PE[k]; c=5
                    else:
                        iv=[sum(ME[k][0][:i]) for i in range(len(ME[k][0]))]; c=ME[k][1]; assert sum(ME[k][0])==12
                    assert cells==c; gg=g if g<c else 0
                    ks_,m=le(svg); L=len(iv)
                    if fam=='messiaen': assert ks_==0
                    else: assert (ks_*7)%12==((root+3)%12 if MI[k] else root)
                    assert [v%12 for v in m[:-1]]==[(root+iv[(gg+i)%L])%12 for i in range(L)] and m[-1]-m[0]==12 and m==sorted(set(m)) and mn<=m[0]<mn+12,(ins,fam,k,w,g,m)
                    assert [pc(x) for x in txt]==[v%12 for v in m]
                    if ins=='piano' and g==0: names[fam,k,w]=' '.join(txt[:-1])
                    n+=1
    assert n==19992,n
    for k in range(1,8): print('M',k,'|',names['messiaen',k,'C'],'|',names['messiaen',k,'B'],'|',names['messiaen',k,'F#'],'|',names['messiaen',k,'Db'])
    for k in range(7): print('P',k,'|',names['pentas',k,'C'],'|',names['pentas',k,'Eb'],'|',names['pentas',k,'G#' if MI[k] else 'Ab'])
    print('letra dobrada/triplicada:',[(a,v) for a,v in names.items() if a[0]=='messiaen' and any(sum(x[0]==l for x in v.split())>2 for l in LT)][:3])
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]
        for l in('pt','en','es','de','fr','it'):
            pg.evaluate("l=>document.querySelector(`#app [data-idioma=${l}]`).click()",l)
            for f in('pentas','messiaen','tonal'):
                pg.evaluate("f=>{escolha.forma='escalas';escolha.familia=f;aplicar();ordemAtual=[listaAtual[8]];posicao=0;(tela='estudo',desenhar());el('opcoes').hidden=false}",f)
                bad+=pg.evaluate("[...document.querySelectorAll('.seg button,#campo button')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+1||e.offsetHeight>60)).map(e=>e.innerText)"); assert 'undefined' not in pg.inner_text('body') and '{' not in pg.inner_text('body')
            if w==390:
                pg.click('#abrirGuia')
                for i in range(4):
                    if pg.evaluate("document.querySelector('.guia-caixa').offsetHeight")>h: bad.append(l+str(i))
                    pg.click('#guiaAvancar')
        assert not bad and pg.evaluate("document.documentElement.scrollWidth")==w,(w,bad[:8])
    assert not errs,errs; b.close()
