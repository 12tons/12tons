"""Escolher quais coleções compartilhar."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome()); cx=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=2,locale='pt-BR',has_touch=True); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.add_init_script("localStorage.setItem('sorteador_guia_off_v1','1');navigator.share=async d=>{window.enviado=d};localStorage.setItem('sorteador_colecoes_v1',JSON.stringify([...Array(10)].map((_,i)=>({id:'c'+i,nome:i==4?'Um nome de coleção bem comprido mesmo 40':'Coleção '+(i+1),ints:[0,i+1],serie:i%2==1}))))")
    pg.goto(U); pg.click('#abertura'); pg.click('[data-valor=escalas]'); pg.click('[data-valor=minhas]'); pg.select_option('#colecao','c2'); pg.click('#compartilhar'); L=lambda:pg.evaluate("el('envioEnviar').click()||lerLink(enviado.url).map(c=>c.nome)"); I=lambda i:pg.click(f'#envioLista input[value="{i}"]')
    assert L()==['Coleção 3']; I('c0'); I('c4'); assert L()==['Coleção 1','Coleção 3','Um nome de coleção bem comprido mesmo 40'],L(); assert pg.evaluate("document.querySelector('.todas input').indeterminate"); pg.wait_for_timeout(300); pg.screenshot(path=R+'l.png')
    pg.click('.todas'); assert len(L())==10; pg.click('.todas'); assert pg.is_disabled('#envioEnviar') and pg.is_disabled('#envioCopiar'); I('c9'); assert L()==['Coleção 10']
    pg.click('#envio form button'); pg.evaluate("colecoes=colecoes.slice(0,1);aplicar()"); pg.click('#compartilhar'); assert pg.locator('.todas').count()==0 and L()==['Coleção 1']; pg.click('#envio form button')
    pg.set_viewport_size(dict(width=320,height=568)); assert not e and pg.evaluate("document.documentElement.scrollWidth")==320,e; b.close()
