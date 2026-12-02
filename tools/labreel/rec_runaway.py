# Vertical 1080x1920 Lab demo recorder: hook on green stage + live demo, no outro.
import os, re, sys, time, json, shutil, subprocess
from playwright.sync_api import sync_playwright
REPO=os.environ.get("REPO","/home/claude/vaelolab")
src=open(f"{REPO}/_build/record_lab_demo.py").read()
ns={}
head=src.split("if SLUG == 'cat-ear-card':")[0]
sys_argv=sys.argv; sys.argv=["x","none","/dev/null"]; exec(head,ns); sys.argv=sys_argv
ISOLATE=ns["ISOLATE"].replace("width:460px","width:330px").replace("(1080*0.86/460)","(1080*"+os.environ.get("ZOOM","0.64")+"/330)")
W,H=1080,1920; BASE="http://localhost:8765"
slug,hook,out=sys.argv[1],sys.argv[2],sys.argv[3]
def hook_html(h):
    parts=re.split(r"\*(.+?)\*",h); o=[]
    for i,p in enumerate(parts): o.append(f'<span style="color:#EBD269">{p}</span>' if i%2 else p)
    return "".join(o)
ADD_HOOK="""(html)=>{const f=new FontFace('JostR','url(/fonts/jost-latin-wght-normal.woff2)',{weight:'100 900'});
return f.load().then(ff=>{document.fonts.add(ff);const wrap=document.getElementById('rec-wrap');
wrap.style.flexDirection='column';wrap.style.justifyContent='flex-start';wrap.style.paddingTop=(window.__PT||'340px');
const h=document.createElement('div');h.id='rec-hook';h.innerHTML=html;
h.style.cssText='font-family:JostR,sans-serif;font-weight:700;font-size:'+(window.__HS||'82px')+';line-height:1.08;color:#F2F3EF;text-align:center;max-width:940px;margin:0 auto 60px;text-wrap:balance;';
wrap.insertBefore(h,wrap.firstChild);return true;});}"""
def center(page,sel,nth=0):
    b=page.locator(sel).nth(nth).bounding_box(); return b['x']+b['width']/2,b['y']+b['height']/2,b
def glide(page,x0,y0,x1,y1,steps=30,pause=0.012):
    for i in range(1,steps+1):
        t=i/steps; page.mouse.move(x0+(x1-x0)*t,y0+(y1-y0)*t); time.sleep(pause)
marks={}
def mark(k,t0): marks[k]=round(time.time()-t0,3)
def run_cloth(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    _,_,b=center(page,'.cu-cover')
    x=b['x']+b['width']*0.4; y=b['y']+b['height']*0.85; hh=b['height']
    page.mouse.move(x,y); page.mouse.down(); mark('grab',t0)
    glide(page,x,y,x+10,y-hh*0.22,16,0.02); at(1.6); page.mouse.up()
    at(3.0); page.mouse.move(x,y); page.mouse.down(); glide(page,x,y,x+15,y-hh*0.25,30,0.03)
    at(5.9); page.mouse.up(); mark('drop',t0)
    at(8.7); page.mouse.move(x,y); page.mouse.down(); mark('pull',t0)
    glide(page,x,y,x+30,y-hh*0.6,30,0.025); page.mouse.up(); mark('reveal',t0)
    px,py,_=center(page,'.cu-price'); tx,ty,_=center(page,'.cu-title')
    at(11.9); glide(page,x+30,y-hh*0.6,tx,ty,20,0.03); at(13.6); glide(page,tx,ty,px,py,20,0.03)
    ax,ay,_=center(page,'.cu-again'); at(15.4); glide(page,px,py,ax,ay,20,0.02)
    at(16.4); page.mouse.down(); time.sleep(0.06); page.mouse.up(); mark('again',t0)
    _,_,b2=center(page,'.cu-cover'); cx2,cy2=b2['x']+b2['width']*0.5,b2['y']+b2['height']*0.6
    glide(page,ax,ay,cx2,cy2,16,0.02)
    at(17.3); page.mouse.down(); time.sleep(0.06); page.mouse.up(); mark('tap',t0)
    at(20.0); bx,by,_=center(page,'.cu-cta'); glide(page,cx2,cy2,bx,by,20,0.025)
    at(21.0); page.mouse.down(); time.sleep(0.08); page.mouse.up(); mark('cta',t0)
    at(23.8); glide(page,bx,by,bx+120,by+180,25,0.03)
    at(26.4)
def run_stubborn(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    tr=page.locator('.ss-track').bounding_box(); y=tr['y']+tr['height']/2
    def X(f): return tr['x']+tr['width']*f
    x,_,_=center(page,'.ss-thumb')
    def th(): return center(page,'.ss-thumb')[0]
    page.mouse.move(x,y); page.mouse.down(); mark('grab',t0)
    glide(page,x,y,X(0.62),y,16,0.02); glide(page,X(0.62),y,X(1.05),y,20,0.04)
    at(3.5); page.mouse.up()
    at(4.0); x=th(); page.mouse.move(x,y); page.mouse.down(); glide(page,x,y,X(1.1),y,40,0.05)
    at(7.6); page.mouse.up(); mark('spring',t0)
    at(10.4); x=th(); page.mouse.move(x,y); page.mouse.down(); glide(page,x,y,X(0.25),y,20,0.03); page.mouse.up()
    at(13.2); x=th(); page.mouse.move(x,y); page.mouse.down(); glide(page,x,y,X(1.08),y,30,0.04)
    at(15.6); page.mouse.up()
    at(16.6); x=th(); page.mouse.move(x,y); page.mouse.down(); glide(page,x,y,X(0.45),y,20,0.03); page.mouse.up()
    glide(page,X(0.45),y,X(0.45)+80,y+200,20,0.03)
    at(20.3)
def run_eject(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    ix,iy,_=center(page,'.ej-input'); cx,cy,_=center(page,'.ej-clear')
    page.mouse.move(ix-120,iy+160); glide(page,ix-120,iy+160,cx,cy,20,0.02)
    at(0.9); page.mouse.down(); time.sleep(0.06); page.mouse.up(); mark('eject',t0)
    at(1.7); page.keyboard.type('noodle',delay=120)
    at(3.4); page.mouse.move(cx,cy)
    at(4.2); page.mouse.down(); time.sleep(0.06); page.mouse.up()
    at(5.8); page.keyboard.type('soup',delay=120)
    at(7.6); page.mouse.down(); time.sleep(0.06); page.mouse.up()
    at(10.4); page.keyboard.type('dumplings',delay=160)
    at(13.8); page.keyboard.press('Escape'); mark('esc',t0)
    at(15.4); page.keyboard.type('salad',delay=140)
    at(17.6); page.mouse.down(); time.sleep(0.06); page.mouse.up()
    at(18.9); page.keyboard.type('rice',delay=150)
    glide(page,cx,cy,cx-200,cy+300,20,0.03)
    at(21.95)
def run_scratch(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    _,_,b=center(page,'.sc-foil')
    page.evaluate('''(b)=>{const old=document.getElementById('rec-dot');const d=old.cloneNode();d.id='rec-dot2';old.style.display='none';document.body.appendChild(d);
      const Z=parseFloat(getComputedStyle(document.getElementById('rec-inner')).zoom)||1;
      document.addEventListener('pointermove',e=>{let x=e.clientX,y=e.clientY;const c=document.querySelector('.sc-foil');
        if(c&&!document.querySelector('.sc-card.is-open')&&x>=b.x&&x<=b.x+b.width&&y>=b.y&&y<=b.y+b.height){x=b.x+(x-b.x)*Z;y=b.y+(y-b.y)*Z;}
        d.style.left=x+'px';d.style.top=y+'px';},true);
      document.addEventListener('pointerdown',()=>{d.style.transform='scale(.8)'},true);document.addEventListener('pointerup',()=>{d.style.transform='scale(1)'},true);}''',b)
    L,R=b['x']+40,b['x']+b['width']-40
    def row(f,rev=False,steps=22,pause=0.03):
        y=b['y']+b['height']*f; a,c=(R,L) if rev else (L,R)
        glide(page,page_pos[0],page_pos[1],a,y,4,0.01); glide(page,a,y,c,y,steps,pause); page_pos[:]=[c,y]
    page_pos=[L,b['y']+b['height']*0.12]
    page.mouse.move(*page_pos); page.mouse.down(); mark('scratch',t0)
    row(0.12,steps=26); page.mouse.up()
    at(2.6); page.mouse.down(); row(0.36,True,steps=26); page.mouse.up(); mark('peek',t0)
    at(5.4); page.mouse.down(); row(0.24,steps=30,pause=0.04); page.mouse.up(); mark('reveal',t0)
    at(9.0); x,y,_=center(page,'.sc-prize strong'); glide(page,page_pos[0],page_pos[1],x,y+120,30,0.03)
    at(12.0); glide(page,x,y+120,x+120,y+420,30,0.03)
    at(14.5)
def run_hold(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    def tgt():
        b=page.locator('.hc-btn').bounding_box(); return b['x']+b['width']-34, b['y']+b['height']/2
    def park():
        b=page.locator('.hc-btn').bounding_box(); return b['x']+b['width']+110, b['y']+b['height']/2-10
    pos=[0,0]
    def go(p,steps=14,pause=0.015):
        glide(page,pos[0],pos[1],p[0],p[1],steps,pause); pos[:]=p
    x,y=tgt(); pos[:]=[x+150,y-60]; page.mouse.move(*pos); go((x,y),8,0.01)
    at(0.35); page.mouse.down(); time.sleep(0.08); page.mouse.up(); mark('tap',t0)
    at(2.7); go(tgt(),4,0.01); page.mouse.down(); mark('half',t0); at(3.3); page.mouse.up()
    at(5.0); go(tgt(),4,0.01); page.mouse.down(); mark('hold',t0); at(6.6); page.mouse.up()
    at(6.75); go(park(),12,0.015)
    at(7.25); go(tgt(),10,0.012); page.mouse.down(); mark('rattle',t0); at(11.7); page.mouse.up()
    at(11.8); go(park(),12,0.012); page.focus('.hc-btn'); mark('focus',t0)
    at(12.5); page.keyboard.down('Space'); mark('key',t0); at(14.0); page.keyboard.up('Space')
    at(14.8); go(tgt(),14,0.02)
    at(15.6); go(tgt(),3,0.01); page.mouse.down(); mark('hold2',t0); at(17.3); page.mouse.up()
    at(19.3); go(park(),20,0.03)
    at(22.8)
def run_tear(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    def sb():
        return page.locator('.tc-stub').bounding_box()
    pos=[0,0]
    def go(p,steps=14,pause=0.015):
        glide(page,pos[0],pos[1],p[0],p[1],steps,pause); pos[:]=list(p)
    def click(p,steps=10):
        go(p,steps,0.015); page.mouse.down(); time.sleep(0.07); page.mouse.up()
    def C(sel):
        b=page.locator(sel).bounding_box(); return (b['x']+b['width']/2,b['y']+b['height']/2)
    b=sb(); gx,gy=b['x']+b['width']/2,b['y']+b['height']*0.35
    pos[:]=[gx,gy]; page.mouse.move(gx,gy)
    # the pull is measured in css px of the zoomed stage; PULL=110 css px, zoom Z
    Z=float(page.evaluate("()=>parseFloat(getComputedStyle(document.getElementById('rec-inner')).zoom)||1"))
    def pull_to(f,steps,pause):
        # f = fraction of the tear; dy*0.85+dx*0.5 = f*110 (css px); use dy only, mostly down plus a little right
        dy=f*110/0.95; dx=dy*0.2
        go((gx+dx,gy+dy),steps,pause)
    page.mouse.down(); mark('grab',t0)
    go((gx,gy+12*Z),4,0.01)
    pull_to(0.30,24,0.03)
    at(2.2); pull_to(0.50,18,0.04)
    at(4.05); page.evaluate("()=>{const h=document.getElementById('rec-hook');h.style.transition='opacity .18s';h.style.opacity='0'}"); mark('hookoff',t0)
    at(4.4); pull_to(0.35,14,0.04); pull_to(0.62,22,0.04)
    at(6.6); pull_to(0.45,14,0.04); pull_to(0.66,16,0.04)
    at(9.05); page.mouse.up(); mark('springback',t0)
    go((gx+60*Z,gy+40*Z),12,0.02)
    at(11.55); go((gx,gy),6,0.01); page.mouse.down(); mark('grab2',t0)
    go((gx,gy+12*Z),2,0.01); pull_to(1.15,11,0.01); page.mouse.up(); mark('torn',t0)
    at(13.5); click(C('.tc-copy'),8); mark('copy',t0)
    at(14.9); click(C('.tc-reset'),7); mark('reset1',t0)
    at(15.75); b=sb(); click((b['x']+b['width']/2,b['y']+b['height']*0.5),7); mark('tap',t0)
    at(16.55); click(C('.tc-reset'),7); mark('reset2',t0)
    go((pos[0]+80*Z,pos[1]+30*Z),5,0.01)
    at(17.45); page.keyboard.press('Enter'); mark('enter',t0)
    at(19.3); click(C('.tc-reset'),8); mark('reset3',t0)
    at(19.95); b=sb(); gx,gy=b['x']+b['width']/2,b['y']+b['height']*0.35; go((gx,gy),7,0.01)
    page.mouse.down(); go((gx,gy+12*Z),2,0.01); pull_to(0.55,12,0.02)
    at(21.5); pull_to(1.15,8,0.01); page.mouse.up(); mark('torn2',t0)
    at(22.9); click(C('.tc-copy'),10); mark('copy2',t0)
    at(24.4); go((pos[0]+90*Z,pos[1]+70*Z),12,0.02)
    at(26.2)
def run_naughty(page,t0):
    T=time.time()
    def at(t):
        d=t-(time.time()-T)
        if d>0: time.sleep(d)
    pos=list(START)
    def go(p,steps=14,pause=0.015):
        glide(page,pos[0],pos[1],p[0],p[1],steps,pause); pos[:]=list(p)
    def B():
        b=page.locator('.nb-btn').bounding_box(); return (b['x']+b['width']/2,b['y']+b['height']/2)
    mark('chase0',t0)
    for i,t in enumerate([0.05,0.85,1.65,2.45,3.25,4.0]):
        at(t); go(B(),12,0.022); mark('chase%d'%(i+1),t0)
    at(3.2); page.evaluate("()=>{const h=document.getElementById('rec-hook');h.style.transition='opacity .18s';h.style.opacity='0'}"); mark('hookoff',t0)
    ib=page.locator('.nb input').bounding_box()
    at(4.55); go((ib['x']+ib['width']*0.75,ib['y']+ib['height']/2),12,0.02)
    page.mouse.down(); time.sleep(0.05); page.mouse.up(); mark('focus',t0)
    page.keyboard.press('Home')
    for k in range(4): page.keyboard.press('ArrowRight'); time.sleep(0.09)
    at(5.55); page.keyboard.press('Shift+ArrowRight'); time.sleep(0.12)
    at(5.85); page.keyboard.type('@'); mark('fixed',t0)
    at(6.9); go(B(),16,0.025)
    at(7.65); page.mouse.down(); time.sleep(0.08); page.mouse.up(); mark('sent',t0)
    at(9.3); go((ib['x']+ib['width']*0.75,ib['y']+ib['height']/2),12,0.02)
    page.mouse.down(); time.sleep(0.05); page.mouse.up()
    page.keyboard.press('Home')
    for k in range(4): page.keyboard.press('ArrowRight')
    page.keyboard.press('Shift+ArrowRight'); time.sleep(0.15)
    at(10.0); page.keyboard.type('.'); mark('broken',t0)
    for i,(t,ox,oy) in enumerate([(10.45,-240,150),(11.35,230,160),(12.2,-220,-40)]):
        at(t); p=B(); go((p[0]+ox,p[1]+oy),7,0.012); go(B(),9,0.02); mark('chaseB%d'%i,t0)
    at(13.1)
RUN={'naughty-submit-button':run_naughty,'tear-off-coupon':run_tear,'hold-to-confirm-button':run_hold,'scratch-card-reveal':run_scratch,'cloth-unveil-card':run_cloth,'stubborn-slider':run_stubborn,'eject-clear-input':run_eject}
tmp=f"/tmp/vrec/{slug}"; shutil.rmtree(tmp,ignore_errors=True)
with sync_playwright() as p:
    br=p.chromium.launch(args=["--no-sandbox"])
    ctx=br.new_context(viewport={'width':W,'height':H},record_video_dir=tmp,record_video_size={'width':W,'height':H},color_scheme='light'); ctx.grant_permissions(['clipboard-read','clipboard-write'],origin=BASE)
    page=ctx.new_page(); t0=time.time()
    errs=[]; page.on('pageerror',lambda e: errs.append(str(e)))
    page.goto(f"{BASE}/lab/{slug}.html",wait_until='networkidle')
    page.evaluate('()=>{window.__PT="'+os.environ.get('PT','340px')+'";window.__HS="'+os.environ.get('HS','82px')+'"}'); page.evaluate(ISOLATE); page.evaluate(ADD_HOOK,hook_html(hook))
    if os.environ.get('HIDEHINT'): page.evaluate("()=>{document.querySelector('.tc-hint').style.display='none'}")
    if slug=='eject-clear-input':
        page.evaluate("()=>{const i=document.querySelector('.ej-input');}")
    if slug=='naughty-submit-button':
        # The stage is enlarged with CSS zoom for the recording. The demo measures in screen px
        # (getBoundingClientRect) but its translate() is then zoomed again; divide by the zoom so
        # the button moves exactly as it does on the live page at 100%.
        page.evaluate("""()=>{const Z=parseFloat(getComputedStyle(document.getElementById('rec-inner')).zoom)||1;
          const b=document.querySelector('.nb-btn');let busy=false;
          new MutationObserver(()=>{if(busy)return;const m=/translate\\((-?[\\d.e-]+)px, (-?[\\d.e-]+)px\\)/.exec(b.style.transform);
            if(!m||b.dataset.raw===b.style.transform)return;busy=true;const t='translate('+(m[1]/Z)+'px, '+(m[2]/Z)+'px)';
            b.style.transform=t;b.dataset.raw=b.style.transform;busy=false;}).observe(b,{attributes:true,attributeFilter:['style']});}""")
        page.fill('.nb input','maya.gmail.com'); page.evaluate("()=>document.activeElement.blur()")
        b=page.locator('.nb-btn').bounding_box(); START=(b['x']+b['width']*0.15,b['y']+b['height']*1.6)
        page.mouse.move(START[0]+40,START[1]+60); glide(page,START[0]+40,START[1]+60,b['x']+b['width']*0.3,b['y']+b['height']/2,8,0.02)
        time.sleep(0.5); bb=page.locator('.nb-btn').bounding_box(); START=(b['x']+b['width']*0.3,b['y']+b['height']/2)
        page.mouse.move(*START)
    time.sleep(1.0)
    if os.environ.get('SHOT'):
        if os.environ.get('TORN'): page.click('.tc-stub'); time.sleep(1.2)
        page.screenshot(path=os.environ['SHOT']); sys.exit(0)
    mark('start',t0)
    RUN[slug](page,t0); mark('end',t0)
    vid=page.video.path(); ctx.close(); br.close()
print('errors',errs)
s=marks['start']-0.05
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s),'-to',str(marks['end']),'-i',vid,'-an','-r','30','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],check=True)
rel={k:round(v-s,2) for k,v in marks.items()}
json.dump(rel,open(out+'.marks.json','w')); print(rel)
