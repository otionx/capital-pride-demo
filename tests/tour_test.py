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
    # two-finger pinch zooms, and does not place, drag or select anything
    PE="(t,id,x,y)=>document.getElementById('stage').querySelector('canvas').dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,isPrimary:id===11}))"
    cx,cy=top();ev("PVS.tf=PVS.fov=75");n1=ev("tS().hs.length");y1=ev("PVS.ty")
    ev(f"(()=>{{const f={PE};f('pointerdown',11,{cx-60},{cy});f('pointerdown',12,{cx+60},{cy});f('pointermove',11,{cx-160},{cy});f('pointermove',12,{cx+160},{cy})}})()")
    ck('spreading two fingers zooms in',ev("PVS.tf")<50,ev("PVS.tf"))
    ev(f"(()=>{{const f={PE};f('pointermove',11,{cx-30},{cy});f('pointermove',12,{cx+30},{cy})}})()");ck('pinching two fingers zooms out',ev("PVS.tf")>90,ev("PVS.tf"))
    ev(f"(()=>{{const f={PE};f('pointerup',11,{cx-30},{cy});f('pointermove',12,{cx+200},{cy+40});f('pointerup',12,{cx+200},{cy+40})}})()")
    ck('a pinch does not turn the view or change any item',ev("PVS.ty")==y1 and ev("tS().hs.length")==n1 and ev("T.sel")==None)
    y2=ev("PVS.ty");ev(f"(()=>{{const f={PE};f('pointerdown',11,{cx},{cy});f('pointermove',11,{cx-150},{cy});f('pointerup',11,{cx-150},{cy})}})()");ck('one finger still looks around',ev("PVS.ty")>y2+5)
    ev("PVS.ty=PVS.yaw=40;PVS.tp=PVS.pitch=-30;PVS.tf=PVS.fov=75");pg.wait_for_timeout(200)
    # place a 3D text by clicking
    n0=ev("tS().hs.length");pg.click('.trail [data-tool="text"]');ck('placing hint shown',ev("!document.getElementById('tdraw').hidden"));pg.mouse.click(cx,cy);pg.wait_for_timeout(150)
    ck('3D text placed where clicked',ev("tS().hs.length")==n0+1 and ev("tH().kind")=='text' and near(ev("tH().yaw"),40,1.5) and near(ev("tH().pitch"),-30,1.5),ev("[tH().yaw,tH().pitch]"))
    tid=ev("tH().id")
    ck('it is laid flat as a 3D object',ev("tH().flat")==True and ev(f"!!PW.css.domElement.querySelector('[data-hs=\"{tid}\"]')"))
    pg.fill('#props label:has-text("Text") textarea','PHASE ONE');ck('typing changes the text',ev("tH().label")=='PHASE ONE' and 'PHASE ONE' in pg.inner_text('.pvcss'))
    ev("tTab('i','pos')");a0=ev("[tH().yaw,tH().pitch]");pg.click('.tarrows .r');pg.click('.tarrows .u');a1=ev("[tH().yaw,tH().pitch]");ck('right and up move turn and tilt',near(a1[0],a0[0]+1) and near(a1[1],a0[1]+1),(a0,a1))
    pg.click('.tarrows .l');pg.click('.tarrows .d');a2=ev("[tH().yaw,tH().pitch]");ck('left and down move back',near(a2[0],a0[0]) and near(a2[1],a0[1]))
    pg.click('.tz button:has-text("Closer")');ck('closer changes depth',ev("tH().depth")>0);pg.click('.tz button:has-text("Further")');pg.click('.tz button:has-text("Further")');ck('further changes depth',ev("tH().depth")<0)
    ev("hsSet('rotX',-70);hsSet('rotY',15);hsSet('rotZ',30)");r=ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={tid});const e=n.obj.children[0].rotation;return [e.x,e.y,e.z]}})()")
    ck('X, Y and Z rotation applied in 3D',near(r[0],-70*3.14159265/180,1e-4) and near(r[1],15*3.14159265/180,1e-4) and near(r[2],30*3.14159265/180,1e-4),r)
    pg.click('#props .tseg3 button:has-text("Upright")');ck('stand upright resets rotation',ev("[tH().rotX,tH().rotY,tH().rotZ]")==[0,0,0])
    ev("hsSet('fontSize',60);hsSet('textColor','#ff0000');hsSet('uppercase',true)");ck('text style applied',ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tv-text')).fontSize")=='60px' and ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tv-text')).color")=='rgb(255, 0, 0)')
    ev("tTab('i','anim')");pg.click('#props .tanim button:has-text("Bounce")');ck('animation applied',ev(f"getComputedStyle(PW.css.domElement.querySelector('[data-hs=\"{tid}\"] .tvi')).animationName")=='anbounce')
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
    ev("PVS.ty=PVS.yaw=120;PVS.tp=PVS.pitch=-25");pg.wait_for_timeout(200);na=ev("tS().hs.filter(h=>h.kind==='area').length");pg.click('.trail [data-tool="area"]')
    for dx,dy in [(-200,-80),(180,-90),(220,120),(-190,130)]: pg.mouse.click(cx+dx,cy+dy);pg.wait_for_timeout(60)
    ck('four corners placed',ev("T.draft.length")==4);pg.click('#tdraw button:has-text("Finish")')
    ck('boundary created',ev("tS().hs.filter(h=>h.kind==='area').length")==na+1 and ev("tH().kind")=='area' and ev("tH().points.length")==4)
    aid=ev("tH().id");ck('boundary drawn in 3D with a fill',ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={aid});return !!(n&&n.mesh&&n.line)}})()"))
    ck('corner handles shown',ev("PW.bb.querySelectorAll('.bh[data-pt]').length")==4)
    p0=ev("tH().points[0].slice()");hb=pg.locator('.bh[data-pt="0"]').bounding_box();pg.mouse.move(hb['x']+8,hb['y']+8);pg.mouse.down();pg.mouse.move(hb['x']-50,hb['y']-30,steps=4);pg.mouse.up();p1=ev("tH().points[0]");ck('dragging a corner reshapes it',abs(p1[0]-p0[0])>1,(p0,p1))
    ev("tTab('i','pos')");pg.click('#props button:has-text("Add a corner")');ck('corner added',ev("tH().points.length")==5)
    w0=ev("Math.max(...tH().points.map(p=>p[0]))-Math.min(...tH().points.map(p=>p[0]))");pg.click('.tz button:has-text("Larger")');ck('boundary resized',ev("Math.max(...tH().points.map(p=>p[0]))-Math.min(...tH().points.map(p=>p[0]))")>w0)
    ev("T.sel=null;drawStage()");cx,cy=top();pg.mouse.click(cx,cy+10);ck('clicking inside the boundary selects it',ev("T.sel")==aid)
    # measure line: two clicks
    cx,cy=top()
    nl=ev("tS().hs.filter(h=>h.kind==='line').length");pg.click('.trail [data-tool="line"]');pg.mouse.click(cx-100,cy-180);pg.mouse.click(cx+100,cy-180);ck('measure line from two clicks',ev("tS().hs.filter(h=>h.kind==='line').length")==nl+1 and ev("tH().points.length")==2)
    # plot tag mapped to a live plot
    cx,cy=top()
    pg.click('.trail [data-tool="plot"]');pg.mouse.click(cx+250,cy-150);ck('plot tag shows the live status',ev("tH().kind")=='plot' and ev("U(tH().pid,tH().plot).status").lower() in pg.inner_text('.pvbb').lower())
    pid_=ev("tH().id")
    # image + arrow + others exist as tools
    ck('all ten item kinds offered',ev("document.querySelectorAll('.trail [data-tool]').length")==10)
    pg.click('.trail [data-tool="arrow"]');cx,cy=top();pg.mouse.click(cx-250,cy+160);ck('road arrow lies on the ground',ev("tH().kind")=='arrow' and ev("tH().flat") and ev("tH().rotX")==-70);ev("hsSet('arrowStyle','left')");ck('arrow shape changes',ev("TARROW.left") in ev("PW.css.domElement.innerHTML"))
    # layers
    ev("T.sel=null;T.tabS='layers';drawStage()");ck('layers list matches',ev("document.querySelectorAll('.tly').length")==ev("tS().hs.length"))
    ev(f"tFlag({tid},'hidden')")
    # colour grading and settings
    ev("tGrade('brightness',120)");ck('colour grading applied',ev("PW.gl.domElement.style.filter")=='brightness(1.2)');ev("tGrade(null)");ck('grading reset',ev("PW.gl.domElement.style.filter")=='')
    # reorganised controls
    ev(f"tSel({tid});hsSet('hidden',false)");ck('selection bar shows for the selected item',ev("!document.getElementById('tselbar').hidden") and ev("document.querySelectorAll('#tselbar button').length")>=7)
    ev("PVS.ty=PVS.yaw=10;PVS.tp=PVS.pitch=-20");pg.click('#tselbar button[aria-label^="Move it to the middle"]');ck('move to the middle of the view',near(ev("tH().yaw"),10,.01) and near(ev("tH().pitch"),-20,.01))
    ck('panel has four tabs for an item',ev("[...document.querySelectorAll('#props .tptabs button')].map(b=>b.textContent).join()")=='Content,Style,Position,Animate')
    # animations: looping effect tiles, entrance, delay, replay, apply to all
    ev("tTab('i','anim')");ck('animation tiles show live previews',ev("document.querySelectorAll('#props .tanim .tdemo').length")>=8)
    pg.click('#props .tanim button:has-text("Heartbeat")');ck('new looping effect applied',ev("tH().anim")=='beat' and ev(f"getComputedStyle(document.querySelector('[data-hs=\"{tid}\"] .tvi')).animationName")=='anbeat')
    pg.click('#props .tanim button:has-text("Drop in")');ck('opening animation plays',ev("tH().ent")=='drop' and ev(f"getComputedStyle(document.querySelector('[data-hs=\"{tid}\"] .tve')).animationName")=='indrop')
    ev("hsSet('entDelay',1.5)");ck('opening delay applied',ev(f"getComputedStyle(document.querySelector('[data-hs=\"{tid}\"] .tve')).animationDelay")=='1.5s')
    ev("pvBuild()");ck('opening animation does not replay on ordinary edits',ev(f"getComputedStyle(document.querySelector('[data-hs=\"{tid}\"] .tve')).animationName")=='none');pg.click('#props button:has-text("Play the opening again")');ck('play the opening again',ev(f"getComputedStyle(document.querySelector('[data-hs=\"{tid}\"] .tve')).animationName")=='indrop')
    ev(f"tSel({aid});hsSet('ent','draw');tReplay()");ck('boundary draws itself on',ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={aid});return !!n.ent&&n.line.gapSize>1000}})()"));pg.wait_for_timeout(1500);ck('boundary finishes drawing',ev(f"(()=>{{const n=PW.nodes.find(n=>n.h&&n.h.id=={aid});return !n.ent&&n.line.gapSize<1}})()"))
    ev(f"tSel({pid_});hsSet('anim','pulse')");pg.click('#props button:has-text("Use for every")');ck('animation copied to items of the same kind',ev("tS().hs.filter(h=>h.kind==='plot').every(h=>h.anim==='pulse')"))
    # guided tour
    ev("T.sel=null;tTab('s','guide')");g0=ev("T.guide.length");ev("PVS.ty=PVS.yaw=55;PVS.tp=PVS.pitch=-5");pg.click('#props button:has-text("Add the current view as a stop")');ck('stop added from the current view',ev("T.guide.length")==g0+1 and near(ev("T.guide[T.guide.length-1].yaw"),55,.2))
    pg.fill(f'#tguide .tgs:nth-child({g0+1}) input','Test caption');ck('stop caption saved',ev("T.guide[T.guide.length-1].text")=='Test caption')
    ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).hidden=true;T.sel=null;drawStage()")
    # publish and live view
    ck('publish button offered',ev("document.querySelector('#tpub .btn.p').textContent")=='Publish')
    # preview
    pg.click('.seg button:has-text("Preview")');pg.wait_for_function("PW&&PW.ready");pg.wait_for_timeout(300)
    ck('hidden item absent for visitors',ev(f"!document.querySelector('[data-hs=\"{tid}\"]')") and ev("!document.querySelector('.trail')"))
    ev(f"hsOpen(tS().hs.find(h=>h.id=={pid_}))");ck('plot card shows live details',ev("!document.getElementById('tcard').hidden") and 'Size' in pg.inner_text('#tcard') and 'Facing' in pg.inner_text('#tcard'))
    ev("T.card=null;tSet('autorotate',true)");a=ev("PVS.ty");ev("PVS.idle=3");pg.wait_for_timeout(600);ck('auto-rotate for visitors',ev("PVS.ty")>a);ev("tSet('autorotate',false)")
    ev("T.card=null;tOnly('Available')");ck('status filter hides other plots',ev("[...PW.bb.querySelectorAll('.tv-plot small')].every(e=>e.textContent==='Available')") and ev("PW.bb.querySelectorAll('.tv-plot').length")>=1);ev("tOnly('Available')")
    ck('find a plot lists the plot tags',ev("document.querySelectorAll('.tfind option').length")>=3);ev("tFind(document.querySelectorAll('.tfind option')[1].value)");pg.wait_for_timeout(300);ck('find a plot opens its card',ev("!document.getElementById('tcard').hidden") and 'Plot' in pg.inner_text('#tcard'));ev("T.card=null;tCard()")
    pg.click('#tplay');pg.wait_for_timeout(2600);g=ev("T.guide[0]");ck('guided tour plays to the first stop with its caption',ev("!!T.play&&T.play.i")==0 and near(ev("((PVS.yaw%360)+540)%360-180"),g['yaw'],6) and ev("!document.getElementById('tcap').hidden") and g['text'][:12] in pg.inner_text('#tcap'),ev("[PVS.yaw,PVS.ty]"))
    q=pg.locator('#stage').bounding_box();pg.mouse.click(q['x']+q['width']/2,q['y']+q['height']/2-140);ck('touching the view stops the guided tour',ev("T.play")==None and ev("document.getElementById('tcap').hidden"))
    ev("T.card=null;tCard();T.card='help';tCard()");ck('help card lists the controls','Look around' in pg.inner_text('#tcard'));ev("T.card=null;tCard()")
    pg.click('.tvnav button[aria-label="Next scene"]');pg.wait_for_function("PW&&PW.ready");ck('next scene',ev("T.scene")==1 and near(ev("PVS.ty"),ev("+tS().yaw0")));ev("hsOpen(tS().hs.find(h=>h.kind==='link'))");pg.wait_for_function("PW&&PW.ready");ck('scene jump returns',ev("T.scene")==0)
    pg.click('.seg button:has-text("Edit")');pg.wait_for_function("PW&&PW.ready")
    # publish: the live view fills the whole window and has its own link
    pg.click('#tpub .btn.p');pg.wait_for_function("PW&&PW.ready");pg.wait_for_timeout(400);r=ev("(()=>{const b=document.getElementById('stage').getBoundingClientRect();return [b.left,b.top,b.width,b.height,innerWidth,innerHeight]})()")
    ck('published: live view fills the whole window',ev("T.live")==True and r[0]==0 and r[1]==0 and abs(r[2]-r[4])<2 and abs(r[3]-r[5])<2,r)
    ck('live view has no editing tools and has its own link',ev("!document.querySelector('.trail')") and ev("location.hash")=='#tour' and ev("!!document.querySelector('.tlogo img')"))
    pg.click('.hud .tclose');pg.wait_for_function("PW&&PW.ready");ck('closing returns to the studio',ev("T.live")==False and ev("T.edit")==True and 'Published' in pg.inner_text('#tpub'))
    ev(f"tSel({tid});hsSet('label','DRAFT ONLY')");ck('later edits are marked unpublished','Unpublished changes' in pg.inner_text('#tpub'))
    ev("T.sel=null;tLive(true)");pg.wait_for_function("PW&&PW.ready");ck('live view still shows the published version',ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).label")=='PHASE ONE');ev("tLive(false)");pg.wait_for_function("PW&&PW.ready");ck('draft kept after closing',ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).label")=='DRAFT ONLY');ev(f"tSel({tid});hsSet('label','PHASE ONE');T.sel=null")
    ev("saveNow()");pg.goto('http://127.0.0.1:8776/index.html#tour');pg.reload();pg.wait_for_function("typeof PW!=='undefined'&&PW&&PW.ready",timeout=20000);ck('the link opens the live view directly',ev("T.live")==True and ev("document.getElementById('stage').classList.contains('live')"));pg.click('.hud .tclose');pg.wait_for_function("PW&&PW.ready")
    # persistence
    ev("saveNow()");pg.reload();pg.wait_for_timeout(400);ev("go('v360')");pg.wait_for_function("PW&&PW.ready&&PW.mat.map",timeout=20000)
    ck('kept after reload',ev(f"!!T.scenes[0].hs.find(h=>h.id=={aid})") and ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).label")=='PHASE ONE' and ev(f"T.scenes[0].hs.find(h=>h.id=={tid}).anim")=='beat')
    ns=ev("T.scenes.length");pg.click('#tscenes button:has-text("Add scene")');pg.wait_for_timeout(300);ck('new scene asks for a photo',ev("T.scenes.length")==ns+1 and ev("!document.getElementById('tempty').hidden"));ev("T.tabS='scene';tPanel()");pg.click('#props button:has-text("Delete scene")');pg.wait_for_timeout(300);ck('scene deleted',ev("T.scenes.length")==ns)
    ev(f"T.scene=0;render360()");pg.wait_for_function("PW&&PW.ready");ev(f"tSel({aid})");pg.click('#tselbar button[aria-label="Duplicate"]');ck('duplicate',ev("tH().id")!=aid and ev("tH().kind")=='area');pg.click('#tselbar button[aria-label="Delete"]');ck('delete',ev("T.sel")==None)
    ev("go('plist')");pg.wait_for_timeout(200);ck('viewer released when leaving the page',ev("PW===null"));ev("go('dash')")
    ck('nothing new is requested from outside except fonts',all('fonts.googleapis.com' in u or 'fonts.gstatic.com' in u or 'cdnjs.cloudflare.com/ajax/libs/jspdf' in u for u in ext if 'accounts.google' not in u),[u[:60] for u in ext][:4])
    ck('no script errors',not errs,errs)
    b.close()
finally:srv.terminate()
print(sum(R),'of',len(R),'passed')
sys.exit(0 if all(R) else 1)
