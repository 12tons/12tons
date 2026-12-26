"""Notas e volume do som; os 17 instrumentos soam como o piano; nada toca sozinho."""
import numpy as np
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome('--autoplay-policy=document-user-activation-required')); cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,has_touch=True,locale='pt-BR'); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1')"); pg.goto(U); pg.click('#abertura')
    pg.evaluate("window.log=[];{let f=notaSonora;notaSonora=(c,s,m,q,d,g)=>{log.push([m,+(q-c.currentTime).toFixed(2)]);return f(c,s,m,q,d,g)}};0"); L=lambda:pg.evaluate("()=>{let l=log.map(x=>x[0]);log.length=0;return l}"); W=lambda t=250:pg.wait_for_timeout(t)
    pg.click('[data-valor=escolhido]'); pg.click('#principal'); W(); assert L()==[] and pg.get_attribute('#somAuto','aria-pressed')=='false'; pg.click('#principal'); W(); assert L()==[]; pg.screenshot(path=R+'q0.png'); pg.click('[data-acorde="1"]'); W(); assert len(L())==4; pg.click('#somAuto'); pg.click('#anterior'); W(); assert L()==[60,64,67,71]; assert pg.inner_text('#escutar')=='Parar' and pg.locator('.tocando').count()==1; pg.screenshot(path=R+'q1.png'); W(2300); assert pg.inner_text('#escutar')=='Escutar' and pg.locator('.tocando').count()==0
    pg.click('[data-acorde="4"]'); W(); assert L()==[67,71,74,77]; pg.click('#escutar'); W(); assert L()==[],'para'; pg.click('#escutar'); W(); assert len(L())==28; pg.click('#principal'); W(); assert [x%12 for x in L()]==[7,11,2,6]
    pg.click('#voltarOpcoes'); assert pg.evaluate('tocando')is None; pg.click('[data-valor=escalas]'); pg.click('#principal'); W(700); l=L(); assert [x%12 for x in l]==[7,9,11,0,2,4,6,7]; pg.screenshot(path=R+'q2.png'); pg.click('[data-grau="1"]'); W(); assert L()[0]%12==9; pg.click('[data-grau="1"]'); W(); assert len(L())==8
    pg.click('#somAuto'); pg.click('#principal'); W(); assert L()==[]; pg.click('[data-grau="2"]'); W(); assert L()==[]; pg.click('#escutar'); W(); assert len(L())==8; pg.reload(); pg.click('#abertura'); pg.click('#retomarBotao'); assert pg.get_attribute('#somAuto','aria-pressed')=='false'; pg.click('#escutar'); W(); assert pg.inner_text('#escutar')=='Parar'; assert not e,e
    # som real = concerto, em todos os instrumentos e formas
    n=0; rng={}; ref={}
    for ins in pg.evaluate('Object.keys(INSTRUMENTOS)'):
        for f,fam in(('acordes','tonal'),('acordes','barry'),('arpejos','tonal'),('escalas','tonal'),('escalas','messiaen'),('escalas','pentas')):
            for t,som in pg.evaluate("""([i,f,fam])=>{Object.assign(escolha,{instrumento:i,forma:f,familia:fam,tipo:'maior',grau:0,mess:2});aplicar();return listaAtual.map(t=>{ordemAtual=[t];posicao=0;tela='estudo';desenhar();return [t,somAtual]})}""",[ins,f,fam]):
                assert som[0][0]%12==pc(t.strip('m')),(ins,f,fam,t,som[0]); k=(f,fam,t); v=[sorted(x%12 for x in c) for c in som]; assert ref.setdefault(k,v)==v,(ins,k,v,ref[k]); rng.setdefault(ins,[]).extend(sum(som,[])); n+=1
    print('alturas',n,{k:(min(v),max(v)) for k,v in rng.items()})
    # afinacao e nivel do som gerado
    for notas,forca in(([69],.34),([60,64,67,71],.17),([28],.34),([83],.34)):
        d=np.array(pg.evaluate("""async([ns,g])=>{let c=new OfflineAudioContext(1,44100*1.2,44100);ns.forEach(n=>notaSonora(c,c.destination,n,0,1,g));return Array.from((await c.startRendering()).getChannelData(0))}""",[notas,forca])); S=np.abs(np.fft.rfft(d*np.hanning(len(d)),1<<18)); fr=np.fft.rfftfreq(1<<18,1/44100)
        for m in notas:
            f=440*2**((m-69)/12); w=(fr>f*.97)&(fr<f*1.03); got=fr[w][S[w].argmax()]; assert abs(1200*np.log2(got/f))<6,(m,got,f)
        assert .2<abs(d).max()<.95,(notas,abs(d).max())
    for w,h in((320,568),(360,740),(390,844)):
        pg.set_viewport_size(dict(width=w,height=h)); bad=[]; alt={}
        for l in('en','es','de','fr','it','pt'):
            pg.evaluate("l=>{document.querySelector(`#app [data-idioma=${l}]`).click()}",l); alt[l]=pg.evaluate("Math.round(document.querySelector('.som').offsetHeight/45)"); bad+=pg.evaluate("[...document.querySelectorAll('.som button')].filter(x=>x.scrollWidth>x.clientWidth+1||x.offsetHeight>50).map(x=>x.innerText)")
        assert pg.evaluate('document.documentElement.scrollWidth')==w and not bad and max(alt.values())<=2,(w,bad,alt)
    assert not e,e; b.close()
