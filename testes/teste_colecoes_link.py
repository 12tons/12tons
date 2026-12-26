"""Compartilhar e importar coleções por link; séries e suas formas."""
import random
from comum import *
le=le_serie; random.seed(3)
ROW=[0,11,3,4,8,7,9,5,6,1,2,10]
with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    errs=[]
    def novo(guia=True):
        cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR',permissions=['clipboard-read','clipboard-write']); pg=cx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
        if not guia: pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')")
        return pg
    pg=novo(False); pg.goto(U); pg.click('#abertura'); W=lambda q=None:(q or pg).wait_for_timeout(300); shot=lambda n,q=None:(q or pg).screenshot(path=R+n+'.png')
    pg.click('[data-valor=escalas]'); pg.click('[data-valor=minhas]'); pg.click('#novaColecao'); pg.click('[data-tipo=serie]'); pg.fill('#edNome','Série (nº 1) ~ a.b_c')
    for n in ROW: pg.click(f'#edNotas [data-n="{(n+4)%12}"]')   # comeca em E
    assert '12' in pg.inner_text('#edQuantas'); W(); shot('e0'); pg.click('#edSalvar'); assert pg.evaluate('colecoes[0].ints')==ROW and pg.evaluate('colecoes[0].serie')
    pg.click('#editarColecao'); pg.click('[data-tipo=escala]'); assert pg.evaluate('marcadas')==list(range(12)); pg.click('#edCancelar'); assert pg.evaluate('colecoes[0].ints')==ROW
    pg.click('#novaColecao'); pg.fill('#edNome','Penta minha 🎷'); [pg.click(f'#edNotas [data-n="{n}"]') for n in(1,4,7,10)]; pg.click('#edSalvar')
    # compartilhar
    pg.click('#compartilhar'); W(); shot('e1'); pg.click('#envioCopiar'); W(); l1=pg.evaluate('navigator.clipboard.readText()'); assert pg.inner_text('#envioCopiar')=='Link copiado'; pg.click('#envioLista .todas'); pg.click('#envioCopiar'); W(); l2=pg.evaluate('navigator.clipboard.readText()'); pg.click('#envio form button'); 0
    # aluno abre link pela 1a vez
    al=novo(); al.goto(l2.replace('https://12tons.github.io/12tons/',U)); al.wait_for_timeout(3300); assert al.locator('#entrada').is_visible() and al.locator('#entradaLista li').count()==2 and al.url==U; shot('e2',al); al.click('#entradaForm .principal'); assert al.locator('#guia').is_visible(); al.click('#guiaPular')
    assert al.evaluate("colecoes.map(({nome,ints,serie})=>[nome,ints,!!serie])")==pg.evaluate("colecoes.map(({nome,ints,serie})=>[nome,ints,!!serie])"); assert al.locator('#grupo-minhas').is_visible() and al.inner_text('#principal')=='Sortear'
    al.reload(); al.click('#abertura'); al.click('#guiaPular'); assert al.evaluate('colecoes.length')==2
    # colar de novo nao duplica; conflito de nome; lixo
    al.click('#importar'); al.fill('#entradaTexto','oi! olha '+l2+' abs'); al.click('#entradaForm .principal'); assert al.evaluate('colecoes.length')==2
    al.click('#importar'); al.fill('#entradaTexto','x#colecoes=e037.Penta%20minha%20%F0%9F%8E%B7~e073.ruim~s00.r~e0.x~zz~e02.%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E~e03.%E0%A4'); al.click('#entradaForm .principal'); assert al.evaluate('colecoes.slice(2).map(c=>c.nome)')==['Penta minha 🎷 (2)','<img src=x onerror=alert(1)>'] ,al.evaluate('colecoes'); assert al.locator('img:not(#evImagem)').count()==0
    al.click('#importar'); al.fill('#entradaTexto','nada'); al.click('#entradaForm .principal'); assert 'Não achei' in al.inner_text('#entradaErro'); al.click('#entradaCancelar')
    # link aberto com ciclo em andamento
    al.click('#principal'); W(al); al.evaluate("location.hash='#colecoes=e0369.Dim'"); W(al); assert al.locator('#entrada').is_visible(); al.click('#entradaCancelar'); assert al.locator('#opcoes').is_visible() or al.locator('#estudo').is_visible(); print('compartilhar ok')
    # serie: estudo e formas
    pg.select_option('#colecao',index=0); pg.click('[data-valor=escolhido]'); pg.click('#principal'); W(); shot('e3'); pg.click('[data-grau="2"]'); W(); assert 'inversão' in pg.inner_text('#tituloPauta')
    n=ap=0
    for ins in('piano','violao','saxMib','viola','tuba'):
        clef,tr,mn=pg.evaluate('INSTRUMENTOS')[ins]
        for iv in [ROW,[0,7],[0,11,1]]+[[0]+random.sample(range(1,12),random.randint(4,11)) for _ in range(25)]:
            res=pg.evaluate("""([ins,iv])=>{colecoes=[{id:'x',nome:'X',ints:iv,serie:true}];Object.assign(escolha,{instrumento:ins,colecao:'x'});aplicar();tela='estudo';let o=[];for(const t of ciclo)for(let g=0;g<4;g++){ordemAtual=[t];posicao=0;escolha.grau=g;desenhar();o.push([t,g,el('tom').textContent,el('pauta').innerHTML])}return o}""",[ins,iv]); inv=[-x%12 for x in iv]; F=[iv,iv[::-1],inv,inv[::-1]]
            for t,g,w,svg in res:
                m=[]; 
                for part in svg.split('<g transform')[1:]: a,c=le(part); m+=a; ap+=c
                root=pc(w); assert [v%12 for v in m]==[(root+x)%12 for x in F[g]] and min(m)>=mn and max(m)-min(m)<12,(ins,iv,w,g,m); n+=1
    assert n==6720 and ap==0,(n,ap)
    for w,h in((320,568),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]
        pg.evaluate("colecoes=[{id:'x',nome:'X',ints:[0,3,7]},{id:'y',nome:'Y',ints:[0,7,3],serie:true}];aplicar()")
        for l in('en','es','de','fr','it','pt'):
            pg.evaluate("l=>{document.querySelector(`#app [data-idioma=${l}]`).click();tela='opcoes';desenhar()}",l)
            for ab,di,fe in(('abrirEditor(colecoes[1])','#editor','#edCancelar'),("el('compartilhar').click()",'#envio','#envio form button'),('abrirEntrada(colecoes)','#entrada','#entradaCancelar')):
                pg.evaluate(ab); x=pg.evaluate("[document.querySelector('%s').offsetHeight,document.documentElement.scrollWidth]"%di); assert x[1]==w
                if w==390 and x[0]>h-20: bad.append((l,di,x[0]))
                bad+=pg.evaluate("[...document.querySelectorAll('dialog[open] button,.links button')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.innerText)"); pg.click(fe)
            assert 'undefined' not in pg.inner_text('body')
        assert not bad,(w,bad[:8])
    assert not errs,errs; b.close()
