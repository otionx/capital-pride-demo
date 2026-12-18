#!/usr/bin/env python3
"""Browser tests for the Capital Pride Infra Projects demo (Version 1.0).

What it does
  - serves the repository root on 127.0.0.1 and opens index.html in headless Chrome or Chromium
  - blocks every request that is not to that local server and records it, so nothing can leave the machine
  - drives the app through its own screens and file inputs, and reads the saved data back

Run
  pip install playwright pillow
  python3 tests/make_layouts.py        # only needed if tests/fixtures is missing
  python3 tests/run_tests.py           # add --headed to watch, -k WORD to run matching tests only

Chrome is found on its own; set CHROME=/path/to/chrome to choose one.
The PDF test needs jsPDF 2.5.1, the library the app loads from a CDN. The script fetches the same
version from npm into tests/.cache the first time. Without it the PDF test is reported as SKIPPED.

Everything here is emulation in a desktop browser. It is not a test on a physical phone.
"""
import asyncio, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time, traceback

from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIX = os.path.join(HERE, "fixtures")
CACHE = os.path.join(HERE, ".cache")
PORT = int(os.environ.get("PORT", "8791"))
BASE = f"http://127.0.0.1:{PORT}"
JSPDF_URL = "https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"
SKEY = "capital-pride-demo-data-v1"
# The page itself asks for a web font and the PDF library when it loads (also after a refresh). They are fixed
# addresses that carry no data from any form. The tests block them, or serve the PDF library from a local copy.
PAGE_FURNITURE = {"https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&display=swap", JSPDF_URL}

# Names of other brands that must not appear anywhere in this demo, as a regular expression, for example
#   OTHER_BRANDS="Some Brand|SB" python3 tests/run_tests.py
# Left empty, that one scan is skipped and the run says so.
OTHER_BRANDS = os.environ.get("OTHER_BRANDS", "")

RESULTS = []


class Skip(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def jspdf_path():
    p = os.path.join(CACHE, "jspdf.umd.min.js")
    if os.path.exists(p):
        return p
    try:
        os.makedirs(CACHE, exist_ok=True)
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["npm", "pack", "jspdf@2.5.1"], cwd=d, check=True, capture_output=True, timeout=120)
            with tarfile.open(os.path.join(d, "jspdf-2.5.1.tgz")) as t:
                src = t.extractfile("package/dist/jspdf.umd.min.js").read()
        with open(p, "wb") as f:
            f.write(src)
        return p
    except Exception:
        return None


class App:
    """One browser page on the demo, with network recording."""

    def __init__(self, browser, pdf=None):
        self.browser, self.pdf = browser, pdf
        self.errors, self.requests, self.blocked, self.popups = [], [], [], []

    async def open(self, viewport=(1440, 900), mobile=False, storage=None):
        kw = dict(viewport={"width": viewport[0], "height": viewport[1]}, accept_downloads=True)
        if mobile:
            kw.update(is_mobile=True, has_touch=True, device_scale_factor=3,
                      user_agent="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36")
        self.ctx = await self.browser.new_context(**kw)
        self.page = pg = await self.ctx.new_page()
        self.ctx.on("page", lambda p: self.popups.append(p.url))

        async def route(r):
            u = r.request.url
            if u.startswith(BASE) or u.startswith("data:") or u.startswith("blob:"):
                return await r.continue_()
            if u == JSPDF_URL and self.pdf:
                return await r.fulfill(path=self.pdf, content_type="application/javascript")
            self.blocked.append((r.request.method, u))
            await r.abort()

        await self.ctx.route("**/*", route)
        pg.on("request", lambda q: self.requests.append((q.method, q.url)))
        pg.on("pageerror", lambda e: self.errors.append(str(e)))
        if storage is not None:
            await pg.goto(BASE + "/tests/fixtures/blank.html")
            await pg.evaluate("([k,v])=>localStorage.setItem(k,v)", [SKEY, storage])
        await pg.goto(BASE + "/index.html")
        await pg.wait_for_function("typeof render==='function'&&!!document.querySelector('#main').innerHTML")
        return self

    async def ev(self, js, arg=None):
        return await self.page.evaluate(js, arg)

    async def reload(self):
        await self.ev("saveNow()")
        await self.page.reload()
        await self.page.wait_for_function("typeof render==='function'&&!!document.querySelector('#main').innerHTML")

    async def text(self, sel="#main"):
        return re.sub(r"\s+", " ", await self.page.inner_text(sel))

    async def close(self):
        await self.ctx.close()

    # ---- helpers on the app ----
    async def unit(self, pid, no):
        return await self.ev(
            """([pid,no])=>{const p=P(pid),u=U(pid,no);if(!u)return null;return{no:u.no,status:u.status,area:u.area,av:u.av||'ok',ok:aOK(u),why:u.why||'',
            src:u.src||null,prev:u.prev??null,est:u.est??null,extra:u.extra,facing:u.facing,blk:u.blk,conf:u.conf?{v:u.conf.v,unit:u.conf.unit}:null,
            cost:costOf(p,u),sell:canSell(p,u),block:!!u.block}}""", [pid, no])

    async def upload_layout(self, pid, path, first=True):
        await self.ev("pid=>{S.role='admin';S.pid=pid;L.map=false;go('layout')}", pid)
        await self.ev("pid=>{if(P(pid).real)P(pid).real.sum=null}", pid)
        await self.page.set_input_files('input[type=file][onchange="rlFile(this)"]', path)
        await self.page.wait_for_function("pid=>!L.busy&&!!P(pid).real&&!!P(pid).real.sum", arg=pid, timeout=600000)

    async def snapshot_units(self, pid):
        return await self.ev(
            """pid=>JSON.stringify(P(pid).units.map(u=>({no:u.no,status:u.status,area:u.area,av:u.av||'ok',why:u.why||'',src:u.src||null,
            extra:u.extra,facing:u.facing,conf:u.conf?[u.conf.v,u.conf.unit]:null,block:!!u.block})).sort((a,b)=>String(a.no).localeCompare(String(b.no),undefined,{numeric:true})))""", pid)


def test(fn):
    fn._is_test = True
    return fn


async def view_as(pg, role):
    """Switch the app being viewed the way a person does: the profile circle, then the choice."""
    await pg.click("#whob")
    await pg.click(f"#navdd button >> nth={['admin', 'assoc', 'cust', 'join'].index(role)}")
    await pg.wait_for_function("r=>S.role===r", arg=role)


# ---------------------------------------------------------------- 1. units and pricing

CSV_NO_HEADER_UNIT = (
    "Plot No,Area,Facing,Status\n"
    "1,100 SY,South,Available\n"      # sq.yd, clear
    "2,900 SFT,South,Available\n"     # sq.ft, clear: 900 / 9 = 100 sq.yd
    "3,250,South,Available\n"         # no unit anywhere
    "4,200 SQ,South,Available\n"      # unclear unit
    "5,,South,Available\n"            # no area
    "6,5 SY,South,Available\n"        # implausible
    "7,300 SQM,South,Available\n"     # a unit the app does not price in
    "8,2000 sq.ft,South,Available\n"  # 222.22 sq.yd
)
CSV_HEADER_SQFT = (
    "Plot No,Area (sq.ft),Facing\n"
    "1,900,South\n"                   # heading unit used: 100 sq.yd
    "2,100 SY,South\n"                # row says sq.yd, heading says sq.ft: conflict
    "3,1800,South\n"                  # 200 sq.yd
)


async def new_project_from_csv(app, name, csv_text, rate="12000", extra="500"):
    pg = app.page
    await app.ev("()=>{S.role='admin';S.np=null;go('pnew')}")
    await app.ev("""([name,rate,extra])=>{Object.assign(S.np,{type:'Open plots',name,addr:'Sample location',rate,extra,ceil:'30',basis:'pct',auto:false,useXl:true});render()}""",
                 [name, rate, extra])
    await pg.set_input_files('input[type=file][onchange="npXl(this)"]', files=[{"name": "plots.csv", "mimeType": "text/csv", "buffer": csv_text.encode()}])
    await pg.wait_for_function("()=>S.np&&S.np.xl&&S.np.xl.units.length>0")
    check(await pg.is_enabled("#npGo"), "Create project should be enabled: " + await app.text("#npOut"))
    await pg.click("#npGo")
    await pg.wait_for_function("name=>projects.some(p=>p.name===name)&&S.view==='layout'", arg=name)
    return await app.ev("name=>projects.find(p=>p.name===name).id", name)


async def panel_for(app, pid, no):
    await app.ev("([pid,no])=>{S.role='admin';S.pid=pid;L.map=false;L.std=true;L.sel=no;L.act=null;go('layout')}", [pid, no])
    return await app.text("#ldet")


@test
async def t01_sheet_100sy_and_900sft_save_as_100_sqyd(app):
    """100 SY and 900 SFT each save as 100 sq.yd: ₹12,00,000 base and ₹50,000 extra at ₹12,000 and ₹500 per sq.yd"""
    pid = await new_project_from_csv(app, "Unit Test Plots", CSV_NO_HEADER_UNIT)
    for no, raw, unit in ((1, "100 SY", "sq.yd"), (2, "900 SFT", "sq.ft")):
        u = await app.unit(pid, no)
        check(u["area"] == 100 and u["ok"], f"plot {no}: expected 100 sq.yd verified, got {u}")
        check(u["src"]["raw"] == raw and u["src"]["unit"] == unit and u["src"]["v"] == float(raw.split()[0]), f"plot {no}: source not kept: {u['src']}")
        check(u["cost"] == 1200000 and u["extra"] == 50000, f"plot {no}: cost {u['cost']} extra {u['extra']}")
        t = await panel_for(app, pid, no)
        check("100 sq.yd" in t and "₹12,00,000" in t and "₹50,000" in t, f"plot {no} panel: {t}")
    t = await panel_for(app, pid, 2)
    check("900 SFT" in t, "plot 2 panel should show the size as written: " + t)
    u8 = await app.unit(pid, 8)
    check(u8["area"] == 222.22 and u8["ok"] and u8["src"]["unit"] == "sq.ft", f"plot 8: {u8}")
    # booking form shows the same figures
    await app.ev("pid=>{newBk(pid,1);go('booking')}", pid)
    t = await app.text("#bkOut")
    check("₹12,00,000" in t and "₹50,000" in t and "₹12,50,000" in t, "booking cost summary: " + t)


@test
async def t02_sheet_unclear_sizes_wait_for_review(app):
    """Unit missing, unclear, unsupported, implausible or absent: no price, per-plot review, not bookable"""
    pid = await new_project_from_csv(app, "Unit Test Review", CSV_NO_HEADER_UNIT)
    for no, word in ((3, "No unit"), (4, "not clear"), (5, "no area"), (6, "outside the usual size"), (7, "not clear")):
        u = await app.unit(pid, no)
        check(not u["ok"] and u["area"] is None and u["extra"] == 0 and u["cost"] is None and not u["sell"], f"plot {no} must wait for review: {u}")
        check(word.lower() in u["why"].lower(), f"plot {no} reason should mention '{word}': {u['why']}")
    u3 = await app.unit(pid, 3)
    check(u3["src"]["v"] == 250 and u3["src"]["unit"] is None, f"plot 3 source kept without a unit: {u3['src']}")
    t = await panel_for(app, pid, 3)
    check("Area needs review" in t and "After the area is confirmed" in t and "₹30,00,000" not in t, "plot 3 panel: " + t)
    check(await app.page.is_disabled("#lbk") and await app.page.locator("#lbl").count() == 0, "plot 3 must not offer Book or Block")
    # heading says sq.ft
    pid2 = await new_project_from_csv(app, "Unit Test Heading", CSV_HEADER_SQFT)
    u1, u2, u3 = [await app.unit(pid2, n) for n in (1, 2, 3)]
    check(u1["area"] == 100 and u1["ok"] and u1["src"]["unit"] == "sq.ft", f"heading unit: {u1}")
    check(not u2["ok"] and u2["area"] is None and "do not agree" in u2["why"], f"conflicting units must go to review: {u2}")
    check(u3["area"] == 200 and u3["ok"], f"1800 sq.ft should be 200 sq.yd: {u3}")


EXPECT_CLEAN = {  # plot: (verified?, area in sq.yd)
    10: (True, 100), 12: (True, 100), 13: (True, 167), 19: (True, 180),
    31: (True, 100), 32: (True, 100), 34: (True, 222.22),
    15: (False, None), 16: (False, None), 17: (False, None), 18: (False, None), 33: (False, None), 35: (False, None),
}
TRUTH = {10: 100, 12: 100, 13: 167, 19: 180, 31: 100, 32: 100, 34: 222.22}  # the only sizes that may ever be priced


async def protected_state(app):
    return await app.ev(
        """()=>JSON.stringify({u11:(({area,extra,status,facing,rate})=>({area,extra,status,facing,rate}))(U('P1',11)),u14:(({area,extra,status,facing})=>({area,extra,status,facing}))(U('P1',14)),
        blk14:U('P1',14).block?U('P1',14).block.name:null,
        bookings:bookings.map(b=>[b.id,b.pid,b.unit,b.area,b.plotCost,b.extra,b.total,b.payments.length,b.payments.map(x=>x.rcpt+':'+x.amount).join(',')])})""")


@test
async def t03_drawing_import_units_protected_and_estimates(app):
    """Layout drawing on Green Meadows: 100 SY and 900 SFT become 100 sq.yd; protected plots, bookings and receipts untouched; estimates never priced"""
    before = await protected_state(app)
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    for no, (ok, area) in EXPECT_CLEAN.items():
        u = await app.unit("P1", no)
        check(u is not None, f"plot {no} missing after import")
        check(u["ok"] == ok and u["area"] == area, f"plot {no}: expected ok={ok} area={area}, got ok={u['ok']} area={u['area']} why={u['why']}")
        if not ok:
            check(u["extra"] == 0 and u["cost"] is None and not u["sell"], f"plot {no} must have no price: {u}")
    for no, raw in ((10, "100 SY"), (12, "900 SFT"), (31, "100 SY"), (32, "900 SFT")):
        u = await app.unit("P1", no)
        check(u["src"]["raw"] == raw and u["cost"] == 1200000 and u["extra"] == 50000, f"plot {no}: {u}")
        t = await panel_for(app, "P1", no)
        check("100 sq.yd" in t and "₹12,00,000" in t and "₹50,000" in t, f"plot {no} panel: {t}")
    check(await protected_state(app) == before, "a protected plot, booking or receipt changed during import")
    u33 = await app.unit("P1", 33)
    check(u33["est"] and u33["area"] is None, f"plot 33 has an outline guess but must have no saved area: {u33}")
    bad = await app.ev("()=>P('P1').units.filter(u=>!aOK(u)&&(u.area!=null||u.extra)).map(u=>u.no)")
    check(not bad, f"unverified plots carrying an area or extra charge: {bad}")
    doc = await app.ev("()=>document.body.innerText")
    check(not re.search(r"confirm (all|every)|accept all|approve all", doc, re.I), "a bulk confirm control is on the page")


@test
async def t04_repeated_imports_are_stable(app):
    """Reading the same drawing again, and uploading it again, changes nothing and duplicates nothing"""
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    a = await app.snapshot_units("P1")
    prot = await protected_state(app)
    # confirm one plot by hand, then import twice more
    await app.ev("()=>{const e=areaConfirm(P('P1'),U('P1',33),160,'sq.yd');if(e)throw new Error(e)}")
    b = await app.snapshot_units("P1")
    await app.ev("()=>{P('P1').real.sum=null;rlAgain()}")
    await app.page.wait_for_function("()=>!L.busy&&!!P('P1').real&&!!P('P1').real.sum", timeout=600000)
    c = await app.snapshot_units("P1")
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    d = await app.snapshot_units("P1")
    def diff(x, y):
        return [(i, j) for i, j in zip(json.loads(x), json.loads(y)) if i != j] or (len(json.loads(x)), len(json.loads(y)))
    check(b == c, f"units changed when the drawing was read again: {diff(b, c)}")
    check(c == d, f"units changed when the drawing was uploaded again: {diff(c, d)}")
    check(a != b, "the hand confirmation should be the only difference")
    u33 = await app.unit("P1", 33)
    check(u33["ok"] and u33["area"] == 160 and u33["conf"] == {"v": 160, "unit": "sq.yd"}, f"hand-confirmed area lost: {u33}")
    check(await protected_state(app) == prot, "protected data changed on a repeated import")
    nos = json.loads(d)
    check(len(nos) == len({str(x["no"]) for x in nos}), "duplicate plot numbers after repeated imports")


@test
async def t05_facing_edit_and_refresh_keep_plot_unverified(app):
    """Saving a facing and block-label edit, then refreshing, leaves an unverified plot unverified and unbookable"""
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    pg = app.page
    t = await panel_for(app, "P1", 15)
    check("Area needs review" in t, "plot 15 should be waiting for review: " + t)
    await pg.click("#led")
    check(await pg.locator("#lea").count() == 0 and await pg.locator("#ldet input[type=number]").count() == 0, "the facing form must not have an area field")
    await pg.select_option("#lef", "South West")
    await pg.fill("#leb", "Z9")
    await pg.click("#lsv")
    u = await app.unit("P1", 15)
    check(u["facing"] == "South West" and u["blk"] == "Z9", f"edit not saved: {u}")
    check(not u["ok"] and u["area"] is None and u["extra"] == 0 and u["conf"] is None, f"facing edit changed the area state: {u}")
    await app.reload()
    u = await app.unit("P1", 15)
    check(u["facing"] == "South West" and u["blk"] == "Z9" and not u["ok"] and u["area"] is None and not u["sell"], f"after refresh: {u}")
    t = await panel_for(app, "P1", 15)
    check("Area needs review" in t and await pg.is_disabled("#lbk") and await pg.locator("#lbl").count() == 0, "after refresh plot 15 must not be bookable: " + t)
    # the functions behind the buttons refuse too
    r = await app.ev("""()=>{S.pid='P1';L.sel=15;S.lby='CPI00009';const before=U('P1',15).status,n=bookings.length;lBook();const view=S.view;
        const blk=setBlock('P1',15,{name:'x',by:'CPI00009',hours:24}),bk=mkBooking({pid:'P1',unit:15,name:'x',mobile:'5000000000',seller:'CPI00009',discount:0,booking:1,plan:'full',bookingDate:TODAY,first:TODAY});
        return{before,after:U('P1',15).status,view,blk,bk:bk===null,n:bookings.length-n}}""")
    check(r == {"before": "Available", "after": "Available", "view": "layout", "blk": False, "bk": True, "n": 0}, f"an unverified plot was blocked or booked: {r}")


@test
async def t06_confirm_area_unlocks_only_that_plot(app):
    """Confirm area needs an explicit value and unit, and unlocks only the plot it was pressed for"""
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    pg = app.page
    waiting = await app.ev("()=>P('P1').units.filter(u=>!aOK(u)).map(u=>u.no)")
    check(set(waiting) >= {15, 16, 17, 18, 33, 35}, f"expected plots waiting: {waiting}")
    await panel_for(app, "P1", 16)
    await pg.click("#lca")
    check(await pg.input_value("#acu") == "", "the unit must not be chosen for the user when it was not clear")
    check(await pg.input_value("#acv") == "200", "the value as read should be offered, not an estimate")
    await pg.click("#acgo")
    check(not (await app.unit("P1", 16))["ok"], "confirmed without a unit")
    check("Choose the unit" in await app.text("#ace"), "missing-unit message not shown")
    await pg.fill("#acv", "")
    await pg.select_option("#acu", "sq.ft")
    await pg.click("#acgo")
    check(not (await app.unit("P1", 16))["ok"], "confirmed without a value")
    await pg.fill("#acv", "1800")
    await pg.select_option("#acu", "sq.ft")
    await pg.click("#acgo")
    u = await app.unit("P1", 16)
    check(u["ok"] and u["area"] == 200 and u["conf"] == {"v": 1800, "unit": "sq.ft"} and u["cost"] == 2400000 and u["extra"] == 100000 and u["sell"], f"plot 16 after confirm: {u}")
    check(u["src"]["raw"] == "200 SQ", f"the size as read must be kept after confirming: {u['src']}")
    still = await app.ev("()=>P('P1').units.filter(u=>!aOK(u)).map(u=>u.no)")
    check(set(still) == set(waiting) - {16}, f"confirming plot 16 changed other plots: before {waiting}, after {still}")
    t = await panel_for(app, "P1", 16)
    check(await pg.is_enabled("#lbk") and await pg.locator("#lbl").count() == 1 and "₹24,00,000" in t, "plot 16 should now be bookable: " + t)
    await panel_for(app, "P1", 17)
    check(await pg.is_disabled("#lbk"), "plot 17 must still be locked")
    # the plot with only an outline guess: the guess is not offered as the value
    await panel_for(app, "P1", 35)
    await pg.click("#lca")
    check(await pg.input_value("#acv") in ("400", ""), "value offered for plot 35 must be the size as read or empty")
    await panel_for(app, "P1", 33)
    await pg.click("#lca")
    check(await pg.input_value("#acv") == "" and await pg.input_value("#acu") == "", "an outline guess must never be pre-filled")
    # a booked plot's area cannot be re-confirmed
    e = await app.ev("()=>areaConfirm(P('P1'),U('P1',11),123,'sq.yd')")
    check(e and "locked" in e and (await app.unit("P1", 11))["area"] == 300, f"booked plot area changed: {e}")


@test
async def t07_unverified_plots_hidden_from_every_booking_screen(app):
    """Unverified plots are not offered for booking, blocking, sharing or the calculator on any screen"""
    await app.upload_layout("P1", os.path.join(FIX, "layout-clean.png"))
    pg = app.page
    waiting = set(map(str, await app.ev("()=>P('P1').units.filter(u=>!aOK(u)).map(u=>u.no)")))
    await app.ev("()=>{newBk('P1');go('booking')}")
    opts = set(await pg.eval_on_selector_all("#bkUnit option", "o=>o.map(x=>x.value)"))
    check(opts and not (opts & waiting), f"booking form offers unverified plots: {opts & waiting}")
    await app.ev("()=>{calcPick('P1');go('team')}")
    copts = set(await pg.eval_on_selector_all("#main select option", "o=>o.map(x=>x.value)"))
    check(not (copts & waiting), f"calculator offers unverified plots: {copts & waiting}")
    # associate app
    await app.ev("()=>{S.role='assoc';S.mpid='P1';S.msel=15;mt('projects')}")
    t = await app.text("#main")
    check("confirming the area" in t and "Ask office to block" not in t, "associate app offers an unverified plot: " + t[:400])
    href = await pg.get_attribute("a[href^='https://wa.me/?text=']", "href")
    from urllib.parse import unquote
    listed = set(re.findall(r"\d+", unquote(href).split("Available plots:")[1]))
    check(not (listed & waiting), f"availability message lists unverified plots: {listed & waiting}")
    await app.ev("()=>{S.msel=10;render()}")
    check("Ask office to block" in await app.text("#main"), "a verified available plot should still be offered")
    # demo mode: the WhatsApp share button opens nothing and sends nothing
    await pg.click("a[href^='https://wa.me/?text=']")
    check("Demo: WhatsApp is not opened and nothing is sent" in await app.text("#toast"), "the demo WhatsApp notice was not shown")
    check(not app.popups and not [b for b in app.blocked if "wa.me" in b[1]], f"WhatsApp was opened: {app.popups} {app.blocked}")
    await app.ev("()=>{S.role='admin';L.rev=true;S.pid='P1';go('layout')}")
    check(await pg.locator("#lrev[aria-pressed=true]").count() == 1, "the Area to confirm filter should be shown")


@test
async def t08_no_bookable_plots_both_entry_points(app):
    """A project with no eligible plot shows 'No bookable plots' and a way back to layout review from both booking entry points"""
    pg = app.page
    # a project whose plots all wait for review, and an empty project that reads its plots from a drawing
    pid = await new_project_from_csv(app, "No Unit Estate", "Plot No,Area,Facing\n1,250,South\n2,300,South\n3,,South\n")
    await app.ev("()=>{S.np=null;go('pnew');Object.assign(S.np,{type:'Open plots',name:'Empty Estate',addr:'Sample location',rate:'9000',extra:'0',ceil:'30',auto:true,useXl:false});render()}")
    await pg.click("#npGo")
    await pg.wait_for_function("()=>projects.some(p=>p.name==='Empty Estate')")
    pid0 = await app.ev("()=>projects.find(p=>p.name==='Empty Estate').id")
    for target, phrase in ((pid, "waiting for the area to be confirmed"), (pid0, "have been added yet")):
        # entry point 1: Bookings > New booking, then choose the project
        await app.ev("()=>goNav('booking')")
        await pg.click("text=New booking")
        first_unit = await app.ev("()=>S.bk.unit")
        check(first_unit is not None, "the default project should still have bookable plots")
        await pg.select_option("#main select >> nth=0", target)
        check(await pg.locator("#nobk").count() == 1, "No bookable plots card missing")
        t = await app.text("#nobk")
        check("No bookable plots" in t and phrase in t, "wrong message: " + t)
        check(await app.ev("()=>S.bk.unit") is None and await app.ev("()=>S.bk.pid") == target, "the booking kept another project's plot")
        check(await pg.locator("#bkBar").count() == 0 and await pg.locator("text=Confirm booking").count() == 0, "a booking could still be confirmed")
        r = await app.ev("()=>{confirmBk();return bookings.length}")
        await pg.click("#nobkGo")
        check(await app.ev("()=>S.view") == "layout" and await app.ev("()=>S.pid") == target, "the button did not lead back to the layout review")
        check(await app.ev("()=>bookings.length") == r, "a booking was created")
        # entry point 1b: Home > Create client, and a direct start on this project
        await app.ev("target=>{go('dash');newBk(target);go('booking')}", target)
        check(await pg.locator("#nobk").count() == 1, "direct start on the project should show No bookable plots")
        # switching back to a project with plots picks one of its own plots
        await pg.select_option("#nobkP", "P1")
        u = await app.ev("()=>[S.bk.pid,S.bk.unit,canSell(P('P1'),U('P1',S.bk.unit))]")
        check(u[0] == "P1" and u[2], f"switching back to Green Meadows: {u}")
    # entry point 2: the plot panel on the layout
    await panel_for(app, pid, 1)
    check(await pg.is_disabled("#lbk"), "Book must be disabled on an unverified plot")
    await app.ev("()=>lBook()")
    check(await app.ev("()=>S.view") == "layout", "lBook opened the booking form for an unverified plot")
    await app.ev("pid0=>{S.pid=pid0;L.sel=null;go('layout')}", pid0)
    check("No plots yet" in await app.text("#lmap"), "empty project layout message")
    # every eligible plot taken: the same card, with the other reason
    await app.ev("""()=>{const p=projects.find(p=>p.name==='No Unit Estate');p.units.forEach(u=>{const e=areaConfirm(p,u,200,'sq.yd');if(e)throw new Error(e);u.status='Mortgage'})}""")
    await app.ev("pid=>{newBk(pid);go('booking')}", pid)
    check("under mortgage" in await app.text("#nobk"), "reason for a fully taken project: " + await app.text("#nobk"))
    check(not app.errors, f"script errors: {app.errors}")


# ---------------------------------------------------------------- 2. joining, sample only

FORBIDDEN = re.compile(r"aadh|\bpan\b|pan(img|no)|acct|account|ifsc|bank|nom(name|rel|dob|mobile|aad|gender)?$|nominee|chq|cheque|email|occupation", re.I)


async def join_checks(app, step_name):
    pg = app.page
    n = await pg.locator(".phone input:not([type=checkbox]):not([type=radio]), .phone textarea, .phone [contenteditable], .phone input[type=file]").count()
    check(n == 0, f"{step_name}: the joining form has {n} text or file inputs")
    check(await pg.locator("input[type=file]").count() == 0, f"{step_name}: an upload control is on the page")
    t = await app.text(".phone")
    check("Demo only. Nothing is sent." in t, f"{step_name}: demo notice missing: {t[:200]}")
    imgs = await pg.eval_on_selector_all(".phone img", "e=>e.map(x=>x.getAttribute('src'))")
    check(all(s.startswith("samples/") or s == "logo-stack-dark.png" for s in imgs), f"{step_name}: non-bundled picture {imgs}")


async def run_join(app, refresh_at=None):
    pg = app.page
    await view_as(pg, "join")
    await join_checks(app, "start")
    await pg.click("#jgo")
    name = await app.ev("()=>J.g.name")
    for step in range(4):
        await join_checks(app, f"step {step + 1}")
        if step == 0:
            await pg.click("#jregen")
            name2 = await app.ev("()=>J.g.name+'|'+J.g.mobile")
            check(re.fullmatch(r"[A-Z][a-z]+ (Sample|Demo|Example|Specimen|Placeholder)\|50000 \d{5}", name2), f"generated details: {name2}")
            await pg.select_option("#j_intro", "CPI00005")
        if step == 2:
            await pg.click("#jpic")
        if refresh_at == step:
            g = await app.ev("()=>JSON.stringify([J.step,J.role,J.intro,J.g])")
            await app.reload()
            check(await app.ev("()=>S.role") == "admin", "after a refresh the demo opens on the office app")
            await view_as(pg, "join")
            check(await app.ev("()=>JSON.stringify([J.step,J.role,J.intro,J.g])") == g, "the half-done demo form was not kept across the refresh")
            await join_checks(app, f"step {step + 1} after refresh")
        await pg.click("#jnext")
    t = await app.text(".phone")
    check("Demo finished" in t and "No message, e-mail or form was sent" in t, "finish screen: " + t)
    return await app.ev("()=>apps[0]")


@test
async def t09_join_flow_is_sample_only_start_to_finish(app):
    """Joining: demo notice on every step, no text or file inputs, generated details, bundled pictures, nothing sent, survives refresh"""
    start = len(app.requests)
    before_log = await app.ev("()=>waLog.length")
    rec = await run_join(app, refresh_at=1)
    check(rec["sample"] is True and rec["status"] == "Submitted" and rec["intro"] == "CPI00005", f"record: {rec}")
    check(not [k for k in rec if FORBIDDEN.search(k)], f"forbidden fields on the record: {list(rec)}")
    check(re.fullmatch(r"50000 \d{5}", rec["mobile"]) and rec["photo"].startswith("samples/") and rec["doc"] == "samples/sample-document.svg", f"record: {rec}")
    # network: only GETs to this server; nothing posted, nothing external, no popup
    reqs = app.requests[start:]
    odd = [r for r in reqs if not (r[0] == "GET" and (r[1].startswith(BASE) or r[1] in PAGE_FURNITURE))]
    check(not odd, f"unexpected requests during joining: {odd}")
    check(not [u for m, u in reqs if u.startswith(BASE) and "?" in u], "a request carried form data in its address")
    check(not [m for m, u in reqs if m != "GET"], "something was posted during joining")
    check(not app.popups and not [b for b in app.blocked if "wa.me" in b[1] or "whatsapp" in b[1]], f"WhatsApp or a new window was opened: {app.popups} {app.blocked}")
    log = await app.ev("n=>waLog.slice(0,waLog.length-n)", before_log)
    check(log and all(x["status"] == "Not sent (demo)" for x in log), f"simulated messages must be marked not sent: {log}")
    # refresh after finishing: the sample record is still there and still clean
    await app.reload()
    again = await app.ev("()=>apps[0]")
    check(again["id"] == rec["id"] and again["name"] == rec["name"] and not [k for k in again if FORBIDDEN.search(k)], f"after refresh: {again}")
    # office side: approve the sample request
    pg = app.page
    await app.ev("id=>{S.role='admin';JQ.sel=id;JQ.filter='All';go('join')}", rec["id"])
    t = await app.text("#main")
    check("Demo data only." in t and not re.search(r"Aadhaar number|PAN number|Account number|IFSC|Nominee name", t), "office joining screen: " + t[:300])
    check(await pg.locator("#main input[type=file], #main input[type=text], #main textarea").count() == 0, "office joining screen has free-text or upload inputs")
    for i in range(3):
        await pg.locator("#main .vsec .vchk").nth(i).click()  # each tick redraws the screen
    check(await pg.locator("#main .vchk input:checked").count() == 3, "the three sections were not ticked")
    await pg.click("#jqok")
    a = await app.ev("id=>{const x=apps.find(a=>a.id===id);return[x.status,x.assocId,A(x.assocId).name,A(x.assocId).mobile]}", rec["id"])
    check(a[0] == "Approved" and a[1].startswith("CPI") and a[2] == rec["name"] and a[3] == rec["mobile"], f"approval: {a}")
    allapps = await app.ev("()=>JSON.stringify(apps)")
    check(not re.search(r"aadhaar|\"pan\"|ifsc|acct|nomName|bankName|example\.com", allapps, re.I), "identity or bank fields in the joining records")
    check(not app.errors, f"script errors: {app.errors}")


@test
async def t10_join_flow_on_a_phone_sized_screen_emulated(app_phone):
    """Joining on a phone-sized screen with touch (EMULATED in desktop Chrome, not a physical phone)"""
    rec = await run_join(app_phone)
    check(rec["sample"] is True, f"record: {rec}")
    w = await app_phone.ev("()=>[document.documentElement.scrollWidth,innerWidth]")
    check(w[0] <= w[1] + 2, f"the page scrolls sideways on a phone-sized screen: {w}")
    check(not app_phone.errors, f"script errors: {app_phone.errors}")


OLD_APPS = [
    {"id": "APP-0007", "role": "Associate", "name": "Old Applicant One", "rel": "S/o Someone", "gender": "Male", "dob": "1991-01-02", "mobile": "51234 56789",
     "email": "old.one@mail.invalid", "occupation": "Trader", "address": "12 Old Street", "intro": "CPI00005", "aadhaar": "000011110000", "pan": "AAAAA0000A",
     "bankName": "Old Applicant One", "acct": "000000000001", "acct2": "000000000001", "ifsc": "TEST0000001", "bank": "Test Bank", "branch": "Main",
     "acctType": "Savings", "nomName": "Old Nominee", "nomRel": "Spouse", "nomDob": "1993-03-04", "nomMobile": "52345 67890", "nomAad": "000033330000",
     "aadF": "blob:x", "aadB": "blob:y", "panImg": "blob:z", "chq": "blob:q", "photo": "blob:p", "agree": True,
     "status": "Approved", "assocId": "CPI00015", "assignee": "S2", "on": {"$d": 1765500000000}, "log": ["12 Dec 2026 · Form submitted", "13 Dec 2026 · Approved. ID CPI00015 created"]},
    {"id": "APP-0006", "role": "Director", "name": "Old Applicant Two", "dob": "1980-05-06", "mobile": "53456 78901", "address": "34 Old Road", "intro": "CPI00001",
     "aadhaar": "000022220000", "pan": "BBBBB0000B", "acct": "000000000002", "ifsc": "TEST0000002", "nomName": "Another Nominee", "nomRel": "Father", "nomDob": "1950-01-01",
     "nomMobile": "54567 89012", "status": "Sent back", "reason": "Aadhaar back side photo is not clear", "assignee": None, "on": {"$d": 1765400000000},
     "log": ["11 Dec 2026 · Form submitted", "12 Dec 2026 · Sent back: Aadhaar back side photo is not clear"]},
]


@test
async def t11_old_joining_data_in_the_browser_is_migrated(app, browser, pdf):
    """Joining data saved by an earlier build is replaced with sample data; unrelated demo work is kept"""
    # build a saved state as an earlier build would have left it
    await app.ev("""()=>{P('P2').rate=19500;leads.push(mkLead({by:'CPI00009',name:'Kept Lead',mobile:'50000 77777',pid:'P1'}));
        setBlock('P1',20,{name:'Kept Block',by:'CPI00009',hours:48});P('P1').units.push({no:'77',area:210,facing:'East',extra:105000,status:'Available',rate:null,blk:'A',block:null,log:[],auto:true})}""")
    d = json.loads(await app.ev("()=>snap()"))
    d.pop("sv", None)
    d.pop("jn", None)
    d["apps"] = OLD_APPS
    d["associates"].append({"id": "CPI00015", "name": "Old Applicant One", "role": "Associate", "intro": "CPI00005", "mobile": "51234 56789", "dob": "1991-01-02", "photo": "blob:p"})
    for pid in d["cut"]:
        d["cut"][pid]["CPI00015"] = d["cut"][pid]["CPI00009"]
    d["waLog"] = [{"time": "13 Dec 2026, 10:00", "to": "Old Applicant One", "role": "Applicant", "tpl": "Joining approved", "status": "Queued"},
                  {"time": "12 Dec 2026, 10:00", "to": "Old Applicant Two", "role": "Applicant", "tpl": "Joining request needs a correction", "status": "Queued"}] + d["waLog"]
    keep_bookings = json.dumps(d["bookings"], sort_keys=True)
    old = App(browser, pdf)
    await old.open(storage=json.dumps(d))
    try:
        s = await old.ev("()=>JSON.stringify({apps,associates,waLog})")
        for word in ("Old Applicant", "Old Nominee", "Another Nominee", "000011110000", "000022220000", "AAAAA0000A", "BBBBB0000B", "000000000001", "000000000002",
                     "TEST0000001", "TEST0000002", "mail.invalid", "Old Street", "Old Road", "51234 56789", "52345 67890", "blob:", "Aadhaar back side"):
            check(word not in s, f"old joining detail still present after migration: {word}")
        a = await old.ev("()=>apps")
        check([x["id"] for x in a] == ["APP-0007", "APP-0006"] and [x["status"] for x in a] == ["Approved", "Sent back"], f"ids or statuses lost: {a}")
        check(all(x["sample"] is True and not [k for k in x if FORBIDDEN.search(k)] for x in a), f"records not clean: {a}")
        assoc = await old.ev("()=>A('CPI00015')")
        check(assoc["name"] == a[0]["name"] and assoc["mobile"].startswith("50000 ") and assoc["photo"].startswith("samples/"), f"the associate created from the old request: {assoc}")
        wl = await old.ev("()=>waLog.filter(w=>w.role==='Applicant').map(w=>[w.to,w.status])")
        check(wl and all(st == "Not sent (demo)" for _, st in wl) and wl[0][0] == a[0]["name"], f"related simulated logs: {wl}")
        # unrelated demo work is intact
        kept = await old.ev("""()=>({rate:P('P2').rate,lead:leads.some(l=>l.name==='Kept Lead'),blk:U('P1',20).status==='Blocked'&&U('P1',20).block.name==='Kept Block',
            bookings:JSON.stringify(JSON.parse(snap()).bookings),n:bookings.length})""")
        check(kept["rate"] == 19500 and kept["lead"] and kept["blk"], f"unrelated demo work was lost: {kept}")
        check(json.dumps(json.loads(kept["bookings"]), sort_keys=True) == keep_bookings, "bookings or receipts changed during migration")
        # a plot an earlier layout reading created waits for review instead of keeping a guessed size
        u = await old.unit("P1", "77")
        check(not u["ok"] and u["area"] is None and u["prev"] == 210 and u["extra"] == 0, f"plot from an earlier layout reading: {u}")
        # saving and loading again changes nothing more
        s1 = await old.ev("()=>JSON.stringify(apps)")
        await old.reload()
        check(await old.ev("()=>JSON.stringify(apps)") == s1, "migration is not stable across a second load")
        saved = await old.ev("k=>localStorage.getItem(k)", SKEY)
        check("Old Applicant" not in saved and "000011110000" not in saved, "old details are still in the saved data")
        check(not old.errors, f"script errors: {old.errors}")
    finally:
        await old.close()


# ---------------------------------------------------------------- 3. smoke tests

@test
async def t12_office_bell_and_reminders(app):
    """Office notifications panel and the Reminders screen still work"""
    pg = app.page
    await pg.click("#bell")
    await pg.wait_for_selector("#bellp:not([hidden])")
    t = await app.text("#bellp")
    check("Notifications" in t and re.search(r"overdue|instalment|block|follow-up|joining", t, re.I), "bell panel: " + t[:300])
    n = await pg.locator("#bellp button, #bellp a").count()
    check(n >= 3, f"bell panel has too few items: {n}")
    await pg.keyboard.press("Escape")
    await app.ev("()=>goNav('remind')")
    t = await app.text("#main")
    for tab in ("To do", "Payments", "Cheques", "Registrations", "Plot blocks", "Follow-ups and visits", "Birthdays"):
        check(tab in t, f"Reminders tab missing: {tab}")
    check("Needs action now" in t and "Coming up this week" in t, "To do lists missing")
    for tab in await app.ev("()=>['todo','pay','chq','reg','blk','fu','bd']"):
        await app.ev("t=>{try{rmTab(t)}catch(e){throw new Error('rmTab '+t+': '+e.message)}}", tab)
    # a Call link in the demo places no call
    await app.ev("()=>rmTab('todo')")
    tel = pg.locator("#main a[href^='tel:']").first
    if await tel.count():
        await tel.click()
        check("Demo: no call is placed" in await app.text("#toast"), "the demo call notice was not shown")
    check(not app.popups, f"a window was opened: {app.popups}")
    check(not app.errors, f"script errors: {app.errors}")


@test
async def t13_customer_view(app):
    """Customer app shows the customer's unit, dues and ledger"""
    pg = app.page
    await view_as(pg, "cust")
    t = await app.text("#main")
    check("Capital Pride Customer" in t and "Sridhar Rao" in t, "customer home: " + t[:300])
    check("₹" in t, "customer home shows no amounts")
    for tab in ("emi", "ledger", "docs", "home"):
        await app.ev("t=>ct(t)", tab)
        check(len(await app.text(".phone")) > 60, f"customer tab {tab} is empty")
    await app.ev("()=>ct('ledger')")
    check("₹" in await app.text(".phone") and "R-0001" in await app.text(".phone"), "customer ledger shows no receipts")
    check(not app.errors, f"script errors: {app.errors}")


@test
async def t14_receipt_and_pdf_carry_capital_pride_branding(app):
    """Receipt on screen and the saved PDF use the Capital Pride logo and name"""
    pg = app.page
    await app.ev("()=>{S.role='admin';go('booking');openRc('B1',0)}")
    await pg.wait_for_selector("#modal:not([hidden]) .paper")
    logo = await pg.get_attribute("#modal .plogo", "src")
    alt = await pg.get_attribute("#modal .plogo", "alt")
    check(logo == "logo-stack.png" and alt == "Capital Pride Infra Projects", f"receipt logo: {logo} / {alt}")
    ok = await pg.eval_on_selector("#modal .plogo", "i=>i.complete&&i.naturalWidth>0")
    check(ok, "the receipt logo did not load")
    t = await app.text("#modal")
    check("Sridhar Rao" in t and "R-0001" in t, "receipt text: " + t[:300])
    check(not (OTHER_BRANDS and re.search(OTHER_BRANDS, t)), "another brand's name on the receipt: " + t[:300])
    if not await app.ev("()=>!!window.jspdf"):
        raise Skip("jsPDF could not be loaded (CDN blocked and no local copy), so the PDF itself was not produced")
    await pg.wait_for_function("()=>!!LOGO")
    async with pg.expect_download() as dl:
        await pg.click("#rcSave")
    d = await dl.value
    check(re.fullmatch(r"CapitalPride-Receipt-.*\.pdf", d.suggested_filename), f"PDF name: {d.suggested_filename}")
    data = open(await d.path(), "rb").read()
    check(data[:5] == b"%PDF-" and len(data) > 20000, f"PDF looks wrong: {len(data)} bytes")
    check(b"/Subtype /Image" in data, "the PDF has no logo image")
    check(not (OTHER_BRANDS and re.search(OTHER_BRANDS.encode(), data, re.I) and any(w.encode() in data for w in OTHER_BRANDS.split("|") if len(w) > 4)), "another brand's name inside the PDF")
    if os.environ.get("KEEP_PDF"):
        shutil.copy(await d.path(), os.environ["KEEP_PDF"])
    check(not app.errors, f"script errors: {app.errors}")


@test
async def t15_branding_ids_and_separate_storage(app):
    """Capital Pride name, CPI IDs and the demo's own browser storage key; no other brand's wording on any screen"""
    pg = app.page
    check(await pg.title() == "Capital Pride Infra Projects application prototype", await pg.title())
    ids = await app.ev("()=>associates.map(a=>a.id)")
    check(all(re.fullmatch(r"CPI\d{5}", i) for i in ids), f"associate IDs: {ids}")
    await app.ev("()=>saveNow()")
    keys = await app.ev("()=>Object.keys(localStorage)")
    check(SKEY in keys and not [k for k in keys if "vip" in k.lower()], f"storage keys: {keys}")
    seen = []
    for v in await app.ev("()=>NAV.filter(x=>x.length>1).map(x=>x[0])"):
        await app.ev("v=>go(v)", v)
        seen.append(await pg.inner_text("body"))
    for r in ("assoc", "cust", "join"):
        await view_as(pg, r)
        seen.append(await pg.inner_text("body"))
    check(all(len(x.strip()) > 40 for x in seen), "a screen is empty")
    if OTHER_BRANDS:
        hits = re.findall(r".{0,30}\b(?:" + OTHER_BRANDS + r")\b.{0,30}", "\n".join(seen))
        check(not hits, f"another brand's wording on screen: {hits[:5]}")
    else:
        t15_branding_ids_and_separate_storage.note = "OTHER_BRANDS was not set, so the scan for other brand names was not run"
    mob = await app.ev("()=>JSON.stringify([associates,bookings.map(b=>b.mobile),leads.map(l=>l.mobile),staff,PEOPLE,apps.map(a=>a.mobile)])")
    check(not re.findall(r"(?<!\d)[6-9]\d{4} ?\d{5}(?!\d)", mob), "a sample mobile number is in a real mobile series")
    check(not app.errors, f"script errors: {app.errors}")


@test
async def t16_scan_like_drawing_never_prices_a_wrong_size(app):
    """A scan-like drawing (tilted, blurred, grainy; synthetic): whatever is priced is right, the rest waits for review"""
    before = await protected_state(app)
    await app.upload_layout("P1", os.path.join(FIX, "layout-scan.jpg"))
    rows = await app.ev("()=>P('P1').units.filter(u=>u.src||u.auto||!aOK(u)).map(u=>({no:u.no,ok:aOK(u),area:u.area,raw:u.src?u.src.raw:null,auto:!!u.auto,extra:u.extra}))")
    priced = {r["no"]: r["area"] for r in rows if r["ok"] and r["raw"]}
    wrong = {no: a for no, a in priced.items() if TRUTH.get(no) != a}
    check(not wrong, f"a size was priced that is not on the drawing: {wrong} (all: {rows})")
    check(all(r["area"] is None and r["extra"] == 0 for r in rows if not r["ok"]), f"an unverified plot carries a size or charge: {rows}")
    check(await protected_state(app) == before, "a protected plot, booking or receipt changed")
    n = len(priced)
    t16_scan_like_drawing_never_prices_a_wrong_size.note = (
        f"{n} of {len(TRUTH)} clear sizes were read and priced correctly; "
        f"{len([r for r in rows if not r['ok']])} plots wait for review; plots read: {sorted(priced)}")
    check(n >= 4, f"too few sizes read from the scan-like drawing: {priced}")
    check({10, 12} <= set(priced) or {31, 32} <= set(priced), f"neither pair of 100 SY / 900 SFT plots was read: {priced}")


# ---------------------------------------------------------------- runner

async def main():
    only = sys.argv[sys.argv.index("-k") + 1] if "-k" in sys.argv else ""
    headed = "--headed" in sys.argv
    if not os.path.exists(os.path.join(FIX, "layout-clean.png")):
        subprocess.run([sys.executable, os.path.join(HERE, "make_layouts.py")], check=True)
    open(os.path.join(FIX, "blank.html"), "w").write("<!doctype html><title>blank</title>")
    pdf = jspdf_path()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    tests = [v for k, v in sorted(globals().items()) if getattr(v, "_is_test", False) and only in k]
    try:
        async with async_playwright() as p:
            exe = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
            browser = await p.chromium.launch(headless=not headed, **({"executable_path": exe} if exe else {}), args=["--no-sandbox"])
            for fn in tests:
                names = fn.__code__.co_varnames[:fn.__code__.co_argcount]
                app = App(browser, pdf)
                t0 = time.time()
                try:
                    await app.open(**({"viewport": (390, 844), "mobile": True} if "app_phone" in names else {}))
                    kw = {"app": app, "app_phone": app, "browser": browser, "pdf": pdf}
                    await fn(*[kw[n] for n in names])
                    status, detail = "PASS", getattr(fn, "note", "")
                except Skip as e:
                    status, detail = "SKIPPED", str(e)
                except Exception as e:
                    status, detail = "FAIL", (str(e) if isinstance(e, AssertionError) else traceback.format_exc())
                finally:
                    ext = sorted({u.split("/")[2] for _, u in app.blocked})
                    await app.close()
                RESULTS.append((status, fn.__name__, fn.__doc__.strip(), detail, round(time.time() - t0, 1), ext))
                print(f"{status:8}{fn.__name__}  ({RESULTS[-1][4]}s)\n        {fn.__doc__.strip()}" + (f"\n        -> {detail}" if detail else ""), flush=True)
            await browser.close()
    finally:
        srv.terminate()
    n = {s: sum(1 for r in RESULTS if r[0] == s) for s in ("PASS", "FAIL", "SKIPPED")}
    hosts = sorted({h for r in RESULTS for h in r[5]})
    print(f"\n{n['PASS']} passed, {n['FAIL']} failed, {n['SKIPPED']} skipped of {len(RESULTS)}")
    print("jsPDF for the PDF test: " + ("local copy of version 2.5.1 from npm" if pdf else "not available"))
    print("Requests to other hosts that were blocked during the run (page furniture, never form data): " + (", ".join(hosts) or "none"))
    sys.exit(1 if n["FAIL"] else 0)


if __name__ == "__main__":
    asyncio.run(main())
