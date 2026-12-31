"""A abertura gira e some, também com movimento reduzido."""
from comum import *

with sync_playwright() as p:
    b=p.chromium.launch(**chrome())
    cx=b.new_context(viewport=dict(width=390,height=844)); pg=cx.new_page(); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
    pg.add_init_script("window.sons=0;window.AudioContext=class{constructor(){sons++}};window.zQ=[];window.requestAnimationFrame=f=>{zQ.push(f);return 1};window.zT=t=>{let q=zQ;zQ=[];q.forEach(f=>f(t))}")
    pg.goto(U); pg.wait_for_function("zQ.length",polling=50); pg.evaluate("zT(0)")
    for k,t in enumerate((1,80,200,400,700,1100,1500,1900)):
        pg.evaluate("t=>{zT(t);document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})}",t); pg.screenshot(path=R+f'abertura{k}.png')
    assert not e,e; assert pg.evaluate('sons')==0,'a abertura não tem som'; cx.close()
    cx=b.new_context(viewport=dict(width=390,height=844)); pg=cx.new_page(); pg.goto(U); n=pg.evaluate("new Promise(r=>{let n=0,t=performance.now();(function q(){n++;performance.now()-t<1400?requestAnimationFrame(q):r(n)})()})"); pg.wait_for_timeout(2100); assert pg.locator('#abertura').count()==0
    cx=b.new_context(viewport=dict(width=320,height=568),reduced_motion='reduce'); pg=cx.new_page(); pg.goto(U); pg.wait_for_timeout(300); pg.screenshot(path=R+'rm.png'); pg.wait_for_timeout(2000); assert pg.locator('#abertura').count()==0; b.close()
