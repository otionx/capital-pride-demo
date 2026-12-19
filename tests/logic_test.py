"""Browser checks for the office logic shared with the other build of this app (receipts, cheques, vouchers,
ledgers, plot lists, backup). Run: python3 tests/logic_test.py  (needs Playwright and Chrome at /usr/bin/google-chrome).
It also opens every office page, every report, every voucher form and every master-data form and fails on any script error."""
import json, os, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8791
R = []


def ck(name, cond, extra=""):
    R.append(bool(cond))
    print("PASS" if cond else "FAIL", name, "" if cond else extra)


srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        c = b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        pg = c.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("dialog", lambda d: d.dismiss())
        pg.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        pg.goto(f"http://127.0.0.1:{PORT}/index.html")
        pg.wait_for_timeout(500)
        ev = pg.evaluate
        iso = "(d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'))"

        # ---- typed text is put into capital first letters; codes are left alone
        ck("typed names become capital first letters", ev("tc('JASHWANTH reddy')") == "Jashwanth Reddy")
        ck("short forms, numerals and codes are kept", ev("tc('hmda phase ii a-101 s/o')") == "HMDA Phase II a-101 s/o", ev("tc('hmda phase ii a-101 s/o')"))

        # ---- plot list: company format with boundaries, road charge, and the unit of the size kept
        rows = [["S.No.", "Plot Number", "Square Yards", "Plot Facing", "North", "East", "South", "West", "Status"],
                [1, "101", 200, "100' Road", "100' Road", "Plot 102", "Plot 111", "Plot 100", "Available"],
                [2, "102", "1800 SFT", "East", "Plot 103", "60' Road", "Plot 112", "Plot 101", "Mortgage Plots"],
                [3, "103", 150, "West", "Plot 104", "Plot 99", "Plot 113", "30' Road", "Available"],
                ["", "Total", 550, "", "", "", "", "", ""]]
        x = ev("r=>{const o=xlParse(r,'t');return {n:o.units.length,bd:o.bd,roads:o.roads,u:o.units.map(u=>({no:u.no,src:u.src,facing:u.facing,st:u.status,bd:u.bd,road:u.road}))}}", rows)
        ck("plot list: three plots read, total row ignored", x["n"] == 3, x)
        ck("plot list: boundaries read", x["bd"] and x["u"][0]["bd"]["n"] == "100' Road" and x["u"][1]["bd"]["e"] == "60' Road", x)
        ck("plot list: roads of 60 ft or wider counted", x["roads"] == 2 and x["u"][0]["road"] == 100 and x["u"][1]["road"] == 60 and x["u"][2]["road"] < 60, x)
        ck("plot list: a road in Plot Facing takes its direction from the boundary", x["u"][0]["facing"] == "North", x["u"][0])
        ck("plot list: size keeps its unit (heading says square yards)", x["u"][0]["src"] and x["u"][0]["src"]["v"] == 200 and x["u"][0]["src"]["unit"] == "sq.yd", x["u"][0])
        ck("plot list: a size written in square feet under a square-yard heading is kept as written and sent for review", x["u"][1]["src"] and x["u"][1]["src"]["v"] == 1800 and x["u"][1]["src"]["unit"] == "sq.ft" and bool(x["u"][1]["src"].get("clash")), x["u"][1])
        ck("plot list: mortgage status read", x["u"][1]["st"] == "Mortgage")

        # ---- client receipt by post-dated cheque: needs a cheque date, goes on the cheque list, bounce reverses it
        bid = ev("(()=>{const b=bookings.find(b=>due(b)-paidOf(b)>50000);return b.id})()")
        paid0 = ev(f"paidOf(bookings.find(b=>b.id==='{bid}'))")
        n0 = ev("pdc.length")
        ev(f"(()=>{{S.role='admin';S.vch.credits=0;const b=bookings.find(b=>b.id==='{bid}');S.vf={{pid:b.pid,client:b.id,amount:25000,mode:'Post-dated cheque',ref:'445566',date:{iso}(TODAY)}};go('credits');saveV('credits')}})()")
        ck("post-dated cheque needs its cheque date", ev("pdc.length") == n0)
        ev(f"(()=>{{const d=new Date(TODAY);d.setDate(d.getDate()+10);S.vf.chqDate={iso}(d);saveV('credits')}})()")
        pg.wait_for_timeout(200)
        ck("cheque is listed for clearance with its date", ev("pdc.length") == n0 + 1 and ev("pdc.at(-1).status") == "Pending" and ev("pdc.at(-1).no") == "445566")
        amt = ev(f"bookings.find(b=>b.id==='{bid}').payments.at(-1).amount")
        ck("cheque counts as paid from the receipt date", amt > 0 and ev(f"paidOf(bookings.find(b=>b.id==='{bid}'))") == paid0 + amt)
        t = pg.inner_text("#modal") if pg.locator("#modal:not([hidden])").count() else ""
        ck("receipt prints the cheque date and the realisation note", "realisation" in t.lower(), t[:200])
        ck("receipt does not print the associate's name for the customer", ev(f"(()=>{{const b=bookings.find(b=>b.id==='{bid}');const p=document.querySelector('#modal .paper');return !p||!p.innerText.includes(A(b.seller).name)}})()"))
        ev("closeRc&&closeRc()")
        ev("chq(pdc.length-1,'Bounced')")
        ck("a bounced cheque is taken back out of the ledger", ev(f"paidOf(bookings.find(b=>b.id==='{bid}'))") == paid0 and ev("pdc.at(-1).status") == "Bounced")
        ev("go('remind')")
        ck("reminders page with the cheque list opens", not errs, errs)

        # ---- associate payment: 5% TDS on commission only
        aid = ev("associates.find(a=>a.role!=='Company').id")

        def pay_assoc(cat, amt):
            ev(f"(()=>{{S.vch.debits=VCH.debits.findIndex(v=>v.k==='assoc');S.vf={{}};go('debits');Object.assign(S.vf,{{pid:projects[0].id,assoc:'{aid}',cat:'{cat}',amount:{amt},mode:'Cash',date:{iso}(TODAY)}});saveV('debits')}})()")
            pg.wait_for_timeout(150)
            r = ev("(()=>{const v=vch[0];return {type:v.type,cat:v.cat,amount:v.amount,tds:v.tds||0}})()")
            ev("typeof closeRc==='function'&&closeRc()")
            return r

        v1 = pay_assoc("Commission", 10000)
        v2 = pay_assoc("Incentives", 10000)
        ck("commission voucher has 5% TDS", v1["cat"] == "Commission" and v1["tds"] == 500, v1)
        ck("incentive voucher is paid in full, no TDS", v2["cat"] == "Incentives" and v2["tds"] == 0, v2)
        ck("travel is no longer a category of the associate payment", ev("!CATS.assoc.includes('Travel')"))

        # ---- associate to traveller voucher counts for the associate
        k0 = ev(f"payouts.filter(x=>x.assoc==='{aid}'&&x.cat==='Travel').length")
        ev(f"(()=>{{S.vch.debits=VCH.debits.findIndex(v=>v.k==='trav'&&v.f.includes('assoc'));S.vf={{}};go('debits');const tr=REG.Traveller()[0];Object.assign(S.vf,{{pid:projects[0].id,assoc:'{aid}',pp:tr&&tr.id,veh:'7',vno:'ts09ab1234',start:1000,end:1100,mode:'Cash',date:{iso}(TODAY)}});saveV('debits')}})()")
        pg.wait_for_timeout(150)
        ck("traveller voucher is recorded as travel paid for the associate", ev(f"payouts.filter(x=>x.assoc==='{aid}'&&x.cat==='Travel').length") == k0 + 1, ev("vch[0]"))
        ev("typeof closeRc==='function'&&closeRc()")

        # ---- every report opens, with rows where vouchers were saved
        n_rep = ev("REP.length")
        bad = []
        for i in range(n_rep):
            ev(f"S.rep={i};go('reports')")
            pg.wait_for_timeout(60)
            if errs:
                bad.append((i, errs[:1]))
                errs.clear()
        ck(f"all {n_rep} reports and ledgers open", not bad, bad)
        ev("S.rep=REP.indexOf('Traveller ledger');go('reports')")
        ck("traveller ledger lists the saved voucher", "TS09AB1234" in pg.inner_text("#main"), pg.inner_text("#main")[:300])
        ev(f"S.rep=REP.indexOf('Associate payment ledger');S.repA='{aid}';go('reports')")
        ck("associate payment ledger shows TDS and travel totals", "TDS" in pg.inner_text("#main") and "Travel" in pg.inner_text("#main"))

        # ---- every voucher and master form opens
        bad = []
        for side in ("credits", "debits"):
            for i in range(ev(f"VCH.{side}.length")):
                ev(f"S.vch.{side}={i};S.vf={{}};go('{side}')")
                pg.wait_for_timeout(40)
                if errs:
                    bad.append((side, i, errs[:1]))
                    errs.clear()
        for m in ev("Object.keys(MASTER)"):
            ev(f"S.master={json.dumps(m)};S.step=0;go('master')")
            pg.wait_for_timeout(40)
            if errs:
                bad.append(("master", m, errs[:1]))
                errs.clear()
        ck("every voucher form and master-data form opens", not bad, bad)

        # ---- expense heads: a new category can be added and is offered in the voucher
        ev("S.master=Object.keys(MASTER).find(k=>/expense/i.test(k));S.step=0;go('master')")
        if pg.locator("#exCat").count():
            ev("()=>{document.getElementById('exGrp').value='office';document.getElementById('exCat').value='generator diesel';exAdd()}")
            ck("expense head added (and put in capital first letters)", ev("CATS.office.includes('Generator Diesel')"), ev("CATS.office"))
        else:
            ck("expense head form has Add category", False, "no #exCat field")

        # ---- booking: direct associate panel and who bears the discount
        ev("newBk();go('booking')")
        pg.wait_for_timeout(150)
        ck("new booking shows the direct booking associate panel", pg.locator("#bkDir").count() == 1 and "Direct booking associate" in pg.inner_text("#bkDir"), errs)
        c1 = ev("(()=>{S.bk.discount=10000;S.bk.discBy='company';const a=bkCalc();S.bk.discBy='assoc';const b=bkCalc();const d=x=>x.comm.find(r=>r.kind==='Direct');return {pay:[a.payable,b.payable],dir:[d(a)&&d(a).amount,d(b)&&d(b).amount],gross:[d(a)&&d(a).gross,d(b)&&d(b).gross],by:[a.discBy,b.discBy]}})()")
        ck("discount can be taken from the company or from the direct associate", c1["by"] == ["company", "assoc"] and c1["pay"][0] == c1["pay"][1] and c1["dir"][0] is not None and c1["dir"][1] == c1["gross"][1] - 10000 and c1["dir"][0] == c1["gross"][0], c1)

        # ---- every office page opens
        pages = ev("NAV.filter(x=>x.length>1).map(x=>x[0])")
        bad = []
        for v in pages:
            ev(f"S.role='admin';go({json.dumps(v)})")
            pg.wait_for_timeout(60)
            if errs:
                bad.append((v, errs[:1]))
                errs.clear()
        ck(f"all {len(pages)} office pages open", not bad, bad)

        # ---- backup: download holds everything and is marked as this app's; another app's file is refused
        ev("go('rules')")
        with pg.expect_download() as dl:
            ev("bkDownload()")
        d = dl.value
        data = json.load(open(d.path(), encoding="utf-8"))
        ck("backup file is named for this app", d.suggested_filename.startswith("CapitalPride-backup-") and d.suggested_filename.endswith(".json"), d.suggested_filename)
        ck("backup holds the data and is marked as this app's", data.get("app") == "capital-pride-demo" and len(data["projects"]) >= 1 and "tour" in data and "cats" in data)
        foreign = dict(data)
        foreign.pop("app")
        fp = os.path.join(os.path.dirname(d.path()), "other.json")
        json.dump(foreign, open(fp, "w"))
        ev("()=>{window.__f=document.createElement('input');__f.type='file';document.body.appendChild(__f)}")
        pg.set_input_files("input[type=file]:last-of-type", fp)
        ev("bkPick(window.__f)")
        pg.wait_for_timeout(200)
        ck("a backup from another app is refused", ev("BKP===null"))
        pg.set_input_files("input[type=file]:last-of-type", d.path())
        ev("bkPick(window.__f)")
        pg.wait_for_timeout(200)
        ck("this app's backup is accepted for restore", ev("!!BKP&&BKP.projects>=1"))

        # ---- everything entered is still there after the page is reopened
        ev("saveNow()")
        pg.reload()
        pg.wait_for_timeout(500)
        ck("saved entries survive reopening", ev("pdc.some(c=>c.no==='445566'&&c.status==='Bounced')") and ev("CATS.office.includes('Generator Diesel')") and ev("vch.some(v=>v.cat==='Incentives')"))
        ck("no script errors", not errs, errs)
        b.close()
finally:
    srv.terminate()
print(sum(R), "of", len(R), "passed")
sys.exit(0 if all(R) else 1)
