"""Coleções de notas da pessoa: criar, editar, apagar, grafia e partitura."""
import random
from comum import *
le=le_serie
random.seed(1)
C=[[0,7],[0,3,5,6,7,10],[0,2,4,5,7,8,11],[0,1,4,5,7,8,11],[0,4,8],[0,3,6,9],[0,5,10],list(range(12)),[0,11],[0,1,2]]+[[0]+sorted(random.sample(range(1,12),random.randint(1,11))) for _ in range(60)]
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura'); W=lambda:pg.wait_for_timeout(300); shot=lambda n:pg.screenshot(path=R+n+'.png')
    # fluxo
    pg.click('[data-valor=escalas]'); pg.click('[data-valor=minhas]'); W(); shot('c0'); assert pg.inner_text('#principal')=='+ Nova coleção'; pg.click('#principal'); pg.click('#edSalvar'); assert 'mais uma' in pg.inner_text('#edErro')
    pg.fill('#edNome','Blues <b>x</b> & "Zé"')
    for i in(3,5,6,7,10): pg.click(f'#edNotas [data-n="{i}"]')
    W(); shot('c1'); pg.click('#edSalvar'); assert not pg.locator('#editor').is_visible() and pg.inner_text('#principal')=='Sortear'
    pg.click('#novaColecao'); pg.fill('#edNome','blues <B>x</b> & "zé"'); pg.click('#edNotas [data-n="4"]'); pg.click('#edSalvar'); assert 'Já existe' in pg.inner_text('#edErro'); pg.fill('#edNome',''); pg.keyboard.press('Enter'); assert pg.evaluate('colecoes.map(c=>c.nome)')[1]=='Coleção 1'
    pg.select_option('#colecao',index=0); pg.click('[data-valor=escolhido]'); pg.click('#principal'); W(); assert pg.inner_text('#tituloPauta')=='C • Blues <b>x</b> & "Zé"'; shot('c2')
    pg.click('#principal'); t=pg.inner_text('#tom'); pg.reload(); pg.click('#abertura'); pg.click('#retomarBotao'); assert pg.inner_text('#tom')==t and 'Blues' in pg.inner_text('#tituloPauta')
    pg.click('#voltarOpcoes'); W(); pg.click('#editarColecao'); pg.click('#edNotas [data-n="11"]'); pg.click('#edSalvar'); pg.click('#principal'); W(); assert pg.inner_text('#tom')==t and pg.inner_text('#armadura')=='1 ♭3 4 ♯4 5 ♭7 7'
    pg.click('#voltarOpcoes'); W()
    for k in range(2): pg.click('#editarColecao'); pg.click('#edApagar'); assert pg.evaluate('colecoes.length')==2-k; pg.click('#edApagar')
    assert pg.inner_text('#principal')=='+ Nova coleção' and pg.evaluate("localStorage.getItem('sorteador_colecoes_v1')")=='[]'; pg.reload(); pg.click('#abertura'); assert pg.locator('#opcoes').is_visible(); pg.click('[data-valor=acordes]'); assert pg.inner_text('#principal') in('Continuar','Sortear','Começar'); print('fluxo ok')
    assert pg.evaluate("ciclo.every(r=>{for(let m=1;m<2048;m++){let v=[0];for(let k=0;k<11;k++)if(m>>k&1)v.push(k+1);let n=notasDaColecao(r,v);if(n.some((x,i)=>x.length>2||semitomDe(x)!==(semitomDe(r)+v[i])%12))return false}return true})"); print('grafia das 2047 colecoes x 12 tons ok')
    # pautas
    n=col=0
    for ins in('piano','violao','saxMib','viola','tuba','trompa'):
        clef,tr,mn=pg.evaluate('INSTRUMENTOS')[ins]
        for iv in C:
            res=pg.evaluate("""([ins,iv])=>{colecoes=[{id:'x',nome:'X',ints:iv}];Object.assign(escolha,{instrumento:ins,forma:'escalas',familia:'minhas',colecao:'x'});aplicar();tela='estudo';let o=[];for(const t of ciclo){ordemAtual=[t];posicao=0;escolha.grau=0;desenhar();let k=document.querySelectorAll('#campo button').length;for(let g=0;g<k;g++){escolha.grau=g;desenhar();o.push([t,g,k,el('tom').textContent,el('pauta').innerHTML])}}return o}""",[ins,iv])
            per=next(x for x in(1,2,3,4,6,12) if all((q+x)%12 in iv for q in iv))
            for t,g,k,w,svg in res:
                assert k==sum(q<per for q in iv); m=[]
                for part in svg.split('<g transform')[1:]:
                    a,c=le(part); m+=a; col+=c
                root=pc(w); L=len(iv); assert root==(pc(t)+tr)%12 and [v%12 for v in m[:-1]]==[(root+iv[(g+i)%L])%12 for i in range(L)] and m[-1]-m[0]==12 and m==sorted(set(m)) and mn<=m[0]<mn+12,(ins,iv,w,g,m); n+=1
    assert n==27720 and col==0,(n,col)
    show=pg.evaluate("[[0,3,5,6,7,10],[0,2,4,5,7,8,11],[0,1,4,5,7,8,11],[0,3,6,9],[0,4,7],[0,7],[0,2,6,9],[0,1,3,5,6,8,10],[0,4,8],[0,3,4,6,7,9,10],[...Array(12).keys()]].map(v=>['C','Db','F#','B'].map(r=>notasDaColecao(r,v).join(' ')).join(' | '))"); 0
    pg.evaluate("escolha.instrumento='piano';colecoes=[{id:'x',nome:'Cromática',ints:[...Array(12).keys()]}];aplicar();ordemAtual=ciclo.slice();posicao=0;escolha.grau=0;desenhar();scrollTo(0,0)"); W(); shot('c3')
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]
        for l in('en','es','de','fr','it','pt'):
            pg.evaluate("l=>{document.querySelector(`#app [data-idioma=${l}]`).click();tela='opcoes';desenhar()}",l)
            bad+=pg.evaluate("[...document.querySelectorAll('.seg button,.links button')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+1||e.offsetHeight>62)).map(e=>e.innerText)"); pg.evaluate("abrirEditor(colecoes[0])"); x=pg.evaluate("[el('editor').offsetHeight,document.documentElement.scrollWidth]"); assert x[1]==w and(w<390 or x[0]<h),(l,x); assert 'undefined' not in pg.inner_text('body'); pg.click('#edCancelar')
            if w==390:
                pg.click('#abrirGuia')
                for i in range(4):
                    if pg.evaluate("document.querySelector('.guia-caixa').offsetHeight")>h: bad.append(l+str(i))
                    pg.click('#guiaAvancar')
        assert not bad,(w,bad[:8])
    assert not errs,errs; b.close()
