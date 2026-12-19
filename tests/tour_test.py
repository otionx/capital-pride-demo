"""Browser checks for the 360° studio. Run: python3 tests/tour_test.py (needs Playwright and Chrome at /usr/bin/google-chrome)."""
import os,subprocess,sys,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv=subprocess.Popen([sys.executable,'-m','http.server','8776','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
R=[]
def ck(n,c,x=''): R.append(bool(c));print('PASS' if c else 'FAIL',n,x)
near=lambda a,b,t=1e-6:abs(a-b)<t
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);c=b.new_context(viewport={'width':1440,'height':1000});pg=c.new_page();errs=[];ext=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    def route(r):
        if '127.0.0.1' in r.request.url: r.continue_()
        else: ext.append(r.request.url); r.abort()
    pg.route('**/*',route)
    pg.goto('http://127.0.0.1:8776/index.html');pg.wait_for_timeout(400)
    ev=pg.evaluate
    def top():
        ev("document.getElementById('stage').scrollIntoView({block:'center'})");pg.wait_for_timeout(120);q=pg.locator('#stage').bounding_box();return q['x']+q['width']/2,q['y']+q['height']/2
    ck('3D library not loaded before the page is opened',ev("!window.TOUR3"))
    ev("go('v360')");pg.wait_for_function("PW&&PW.ready&&PW.mat.map",timeout=20000);pg.wait_for_timeout(600)
    ck('sphere photo loaded and drawn',ev("PW.mat.map.image.width")==1920 and ev("!!PW.gl.getContext()"))
    ck('view is not blank',ev("(()=>{PW.gl.render(PW.scene,PW.cam);const g=PW.gl.getContext(),px=new Uint8Array(4);g.readPixels(g.drawingBufferWidth/2|0,g.drawingBufferHeight/2|0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);return px[0]+px[1]+px[2]})()")>60)
    st=pg.locator('#stage').bounding_box();cx,cy=st['x']+st['width']/2,st['y']+st['height']/2
    # look around by dragging and zoom by wheel
    y0=ev("PVS.ty");pg.mouse.move(cx,cy+150);pg.mouse.down();pg.mouse.move(cx-200,cy+150,steps=5);pg.mouse.up();ck('dragging turns the view',ev("PVS.ty")>y0+5)
    f0=ev("PVS.tf");pg.mouse.move(cx,cy);pg.mouse.wheel(0,-400);ck('scrolling zooms',ev("PVS.tf")<f0)
    ev("PVS.ty=PVS.yaw=40;PVS.tp=PVS.pitch=-30;PVS.tf=PVS.fov=75");pg.wait_for_timeout(200)
    # place a 3D text by clicking
    n0=ev("tS().hs.length");pg.click('.ttools [data-tool="text"]');ck('placing hint shown',ev("!document.getElementById('tdraw').hidden"));pg.mouse.click(cx,cy);pg.wait_for_timeout(150)
    ck('3D text placed where clicked',ev("tS().hs.length")==n0+1 and ev("tH().kind")=='text' and near(ev("tH().yaw"),40,1.5) and near(ev("tH().pitch"),-30,1.5),ev("[tH().yaw,tH().pitch]"))
    tid=ev("tH().id")
    ck('it is laid flat as a 3D object',ev("tH().flat")==True and ev(f"!!PW.css.domElement.querySelector('[data-hs=\"{tid}\"]')"))
    pg.fill('#props label:has-text("Text") textarea','PHASE ONE');ck('typing changes the text',ev("tH().label")=='PHASE ONE' and 'PHASE ONE' in pg.inner_text('.pvcss'))
    a0=ev("[tH().yaw,tH().pitch]");pg.click('.tarrows .r');pg.click('.tarrows .u');a1=ev("[tH().yaw,tH().pitch]");ck('right and up move turn and tilt',near(a1[0],a0[0]+1) and near(a1[1],a0[1]+1),(a0,a1))
    pg.click('.tarrows .l');pg.click('.tarrows .d');a2=ev("[tH().yaw,tH().pitch]");ck('left and down move back',near(a2[0],a0[0]) and near(a2[1],a0[1]))
    pg.click('.tz button:has-text("Closer")');ck('closer changes depth',ev("tH().depth")>0);pg.click('.tz button:has-text("Further")');pg.click('.tz button:has-text("Further")');ck('further changes depth',ev("tH().depth")<0)
    ev("hsSet('rotX',-70);hsSet('rotY',15);hsSet('rotZ',30)");r=ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={tid});const e=n.obj.children[0].rotation;return [e.x,e.y,e.z]}})()")
    ck('X, Y and Z rotation applied in 3D',near(r[0],-70*3.14159265/180,1e-4) and near(r[1],15*3.14159265/180,1e-4) and near(r[2],30*3.14159265/180,1e-4),r)
    pg.click('#props button:has-text("Stand upright")');ck('stand upright resets rotation',ev("[tH().rotX,tH().rotY,tH().rotZ]")==[0,0,0])
    ev("hsSet('fontSize',60);hsSet('textColor','#ff0000');hsSet('uppercase',true)");ck('text style applied',ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tv-text')).fontSize")=='60px' and ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tv-text')).color")=='rgb(255, 0, 0)')
    pg.select_option('#props label:has-text("Effect") select','bounce');ck('animation applied',ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tvi')).animationName")=='anbounce')
    ev("hsSet('flat',false)");ck('facing-the-viewer mode',ev(f"!!PW.bb.querySelector('[data-hs=\"{tid}\"]')"))
    # drag a billboard item
    cx,cy=top()
    pg.wait_for_timeout(300);bx=pg.locator(f'.pvbb [data-hs="{tid}"]').bounding_box();pg.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2);pg.mouse.down();pg.mouse.move(bx['x']+bx['width']/2+120,bx['y']+bx['height']/2,steps=5);pg.mouse.up();ck('dragging moves an item',ev("tH().yaw")>a0[0]+3,ev("tH().yaw"))
    yb=ev("tH().yaw");ev("hsSet('lock',true)");pg.wait_for_timeout(300);bx=pg.locator(f'.pvbb [data-hs="{tid}"]').bounding_box();pg.mouse.move(bx['x']+bx['width']/2,bx['y']+bx['height']/2);pg.mouse.down();pg.mouse.move(bx['x']+200,bx['y']+60,steps=5);pg.mouse.up()
    ck('locked item does not move',near(ev(f"tS().hs.find(h=>h.id=={tid}).yaw"),yb));ev(f"tSel({tid});hsSet('lock',false)")
    pg.focus('#stage');yk=ev("tH().yaw");pg.keyboard.press('ArrowRight');ck('arrow key nudges',near(ev("tH().yaw"),yk+1))
    pg.click('#tundo');ck('undo',near(ev(f"tS().hs.find(h=>h.id=={tid}).yaw"),yk));pg.click('#tredo');ck('redo',near(ev(f"tS().hs.find(h=>h.id=={tid}).yaw"),yk+1))
    # boundary
    cx,cy=top()
    ev("PVS.ty=PVS.yaw=120;PVS.tp=PVS.pitch=-25");pg.wait_for_timeout(200);na=ev("tS().hs.filter(h=>h.kind==='area').length");pg.click('.ttools [data-tool="area"]')
    for dx,dy in [(-200,-80),(180,-90),(220,120),(-190,130)]: pg.mouse.click(cx+dx,cy+dy);pg.wait_for_timeout(60)
    ck('four corners placed',ev("T.draft.length")==4);pg.click('#tdraw button:has-text("Finish")')
    ck('boundary created',ev("tS().hs.filter(h=>h.kind==='area').length")==na+1 and ev("tH().kind")=='area' and ev("tH().points.length")==4)
    aid=ev("tH().id");ck('boundary drawn in 3D with a fill',ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={aid});return !!(n&&n.mesh&&n.line)}})()"))
    ck('corner handles shown',ev("PW.bb.querySelectorAll('.bh[data-pt]').length")==4)
    p0=ev("tH().points[0].slice()");hb=pg.locator('.bh[data-pt="0"]').bounding_box();pg.mouse.move(hb['x']+8,hb['y']+8);pg.mouse.down();pg.mouse.move(hb['x']-50,hb['y']-30,steps=4);pg.mouse.up();p1=ev("tH().points[0]");ck('dragging a corner reshapes it',abs(p1[0]-p0[0])>1,(p0,p1))
    pg.click('#props button:has-text("Add a corner")');ck('corner added',ev("tH().points.length")==5)
    w0=ev("Math.max(...tH().points.map(p=>p[0]))-Math.min(...tH().points.map(p=>p[0]))");pg.click('.tz button:has-text("Larger")');ck('boundary resized',ev("Math.max(...tH().points.map(p=>p[0]))-Math.min(...tH().points.map(p=>p[0]))")>w0)
    ev("T.sel=null;drawStage()");cx,cy=top();pg.mouse.click(cx,cy+10);ck('clicking inside the boundary selects it',ev("T.sel")==aid)
    # measure line: two clicks
    cx,cy=top()
    nl=ev("tS().hs.filter(h=>h.kind==='line').length");pg.click('.ttools [data-tool="line"]');pg.mouse.click(cx-100,cy-180);pg.mouse.click(cx+100,cy-180);ck('measure line from two clicks',ev("tS().hs.filter(h=>h.kind==='line').length")==nl+1 and ev("tH().points.length")==2)
    # plot tag mapped to a live plot
    cx,cy=top()
    pg.click('.ttools [data-tool="plot"]');pg.mouse.click(cx+250,cy-150);ck('plot tag shows the live status',ev("tH().kind")=='plot' and ev("U(tH().pid,tH().plot).status").lower() in pg.inner_text('.pvbb').lower())
    pid_=ev("tH().id")
    # image + arrow + others exist as tools
    ck('all ten item kinds offered',ev("document.querySelectorAll('.ttools [data-tool]').length")==10)
    pg.click('.ttools [data-tool="arrow"]');cx,cy=top();pg.mouse.click(cx-250,cy+160);ck('road arrow lies on the ground',ev("tH().kind")=='arrow' and ev("tH().flat") and ev("tH().rotX")==-70);ev("hsSet('arrowStyle','left')");ck('arrow shape changes',ev("TARROW.left") in ev("PW.css.domElement.innerHTML"))
    # layers
    ck('layers list matches',ev("document.querySelectorAll('.tly').length")==ev("tS().hs.length"))
    ev(f"tFlag({tid},'hidden')")
    # colour grading and settings
    ev("tGrade('brightness',120)");ck('colour grading applied',ev("PW.gl.domElement.style.filter")=='brightness(1.2)');ev("tGrade(null)");ck('grading reset',ev("PW.gl.domElement.style.filter")=='')
    # preview
    pg.click('.seg button:has-text("Preview")');pg.wait_for_function("PW&&PW.ready");pg.wait_for_timeout(300)
    ck('hidden item absent for visitors',ev(f"!document.querySelector('[data-hs=\"{tid}\"]')") and ev("!document.querySelector('.ttools')"))
    ev(f"hsOpen(tS().hs.find(h=>h.id=={pid_}))");ck('plot card shows live details',ev("!document.getElementById('tcard').hidden") and 'Size' in pg.inner_text('#tcard') and 'Facing' in pg.inner_text('#tcard'))
    ev("T.card=null;tSet('autorotate',true)");a=ev("PVS.ty");ev("PVS.idle=3");pg.wait_for_timeout(600);ck('auto-rotate for visitors',ev("PVS.ty")>a);ev("tSet('autorotate',false)")
    pg.click('.tvnav button[aria-label="Next scene"]');pg.wait_for_function("PW&&PW.ready");ck('next scene',ev("T.scene")==1 and near(ev("PVS.ty"),84));ev("hsOpen(tS().hs.find(h=>h.kind==='link'))");pg.wait_for_function("PW&&PW.ready");ck('scene jump returns',ev("T.scene")==0)
    pg.click('.seg button:has-text("Edit")');pg.wait_for_function("PW&&PW.ready")
    # persistence
    ev("saveNow()");pg.reload();pg.wait_for_timeout(400);ev("go('v360')");pg.wait_for_function("PW&&PW.ready&&PW.mat.map",timeout=20000)
    ck('kept after reload',ev(f"!!T.scenes[0].hs.find(h=>h.id=={aid})") and ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).label")=='PHASE ONE' and ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).anim")=='bounce')
    ns=ev("T.scenes.length");pg.click('#tscenes button:has-text("Add scene")');pg.wait_for_timeout(300);ck('new scene asks for a photo',ev("T.scenes.length")==ns+1 and ev("!document.getElementById('tempty').hidden"));pg.click('#props button:has-text("Delete scene")');pg.wait_for_timeout(300);ck('scene deleted',ev("T.scenes.length")==ns)
    ev(f"T.scene=0;render360()");pg.wait_for_function("PW&&PW.ready");ev(f"tSel({aid})");pg.click('#props button:has-text("Duplicate")');ck('duplicate',ev("tH().id")!=aid and ev("tH().kind")=='area');pg.click('#props button:has-text("Delete")');ck('delete',ev("T.sel")==None)
    ev("go('plist')");pg.wait_for_timeout(200);ck('viewer released when leaving the page',ev("PW===null"));ev("go('dash')")
    ck('nothing new is requested from outside except fonts',all('fonts.googleapis.com' in u or 'fonts.gstatic.com' in u or 'cdnjs.cloudflare.com/ajax/libs/jspdf' in u for u in ext if 'accounts.google' not in u),[u[:60] for u in ext][:4])
    ck('no script errors',not errs,errs)
    b.close()
finally:srv.terminate()
print(sum(R),'of',len(R),'passed')
sys.exit(0 if all(R) else 1)
