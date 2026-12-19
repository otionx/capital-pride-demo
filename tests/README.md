# Tests

Browser tests for the demo. They run the real page in headless Chrome and drive it through its own screens and file inputs.

```
pip install playwright pillow
python3 tests/run_tests.py            # --headed to watch, -k WORD to run matching tests only
```

Chrome or Chromium must be installed (`CHROME=/path/to/chrome` to choose one). During a run every request that is not to the local test server is blocked and listed at the end.

## What each test covers

| Test | What it checks |
|---|---|
| t01 | A plot sheet with `100 SY` and `900 SFT`: both are saved as 100 sq.yd with the size as written kept, and show ₹12,00,000 plot cost and ₹50,000 extra charges at ₹12,000 and ₹500 per sq.yd, on the plot panel and in the booking form. `2000 sq.ft` becomes 222.22 sq.yd. |
| t02 | Sheet rows with no unit, an unclear unit, an unsupported unit, an implausible size, no size, or a unit that conflicts with the column heading: no price, review needed, not bookable. |
| t03 | A layout drawing read into Green Meadows: `100 SY` and `900 SFT` become 100 sq.yd on existing and on new plots; the registered and blocked plots, every booking and every receipt are unchanged; no plot carries a guessed size; no bulk confirm control exists. |
| t04 | Reading the same drawing again and uploading it again changes nothing, duplicates nothing and keeps an area confirmed by hand. |
| t05 | On a plot waiting for review: saving a facing and block-label edit, then refreshing, leaves it unverified, unpriced and impossible to block or book, from the buttons and from the functions behind them. |
| t06 | Confirm area refuses a missing unit and a missing value, never pre-fills a guess, and unlocks only the plot it was pressed for. A booked plot's area cannot be changed. |
| t07 | Plots waiting for review are absent from the booking form, the commission calculator, the associate app's block request and the availability message. The WhatsApp share button opens nothing. |
| t08 | Projects with no bookable plot (all waiting for review, no plots at all, all taken): "No bookable plots", the right reason, a button to the layout review, no booking possible, no script error, and no plot kept from another project. Checked from Bookings > New booking, from a direct start on the project, and from the plot panel. |
| t09 | Joining from start to finish: the demo notice on every step, no text or file inputs, generated details, bundled pictures only, a refresh half way, a refresh after finishing, only GET requests to the local server and the page's own font and PDF library addresses, nothing posted, no WhatsApp, no new window. Then approval in the office app. |
| t10 | The same joining flow on a phone-sized touch screen. This is emulation in desktop Chrome. |
| t11 | Saved data from an earlier build with identity, bank and nominee details in joining records: after opening, none of it remains, record numbers and statuses are kept, and an unrelated price change, lead, plot block, bookings and receipts are untouched. |
| t12 | The office notification bell and every Reminders tab. A Call link places no call. |
| t13 | The customer app: home, EMIs, ledger and documents. |
| t14 | A receipt on screen and its saved PDF: Capital Pride logo and file name. |
| t15 | Capital Pride title, `CPI` IDs, the demo's own storage key, no sample mobile number in a real mobile series. With `OTHER_BRANDS` set (a list of names that must not appear, for example `OTHER_BRANDS="Some Brand|SB"`), also that none of those names is on any screen, receipt or PDF. |
| t16 | The scan-like drawing: every size that gets a price is the size on the drawing; everything else waits for review; protected plots are unchanged. |

## The two layout drawings

`fixtures/layout-clean.png` and `fixtures/layout-scan.jpg` are drawn by `make_layouts.py`. They are made up for testing and show no real project. The second is the first one tilted, blurred, made grainy and saved as a JPEG on grey paper, to behave like a scan. It is not a scan of a paper drawing.

## What these tests cannot show

- They are not a test on a physical phone. t10 is emulation.
- They do not use a real scanned layout from a project.
- The PDF test uses jsPDF 2.5.1 fetched from npm, the same version the page loads from a CDN, because the test run blocks the CDN.
- The layout reader's accuracy on other drawings is not measured here. The tests check that an unclear reading is never priced, not that every drawing is read fully.

## 360° studio

`python3 tests/tour_test.py` opens the 360° studio in headless Chrome and checks the spherical viewer: the photo loads, dragging and scrolling move the view, items of each kind can be placed, moved, rotated on X, Y and Z, styled, animated, locked, hidden, undone and saved, a boundary can be drawn and reshaped, and the visitor preview works. It also covers the animation tiles and opening animations, the guided tour, the plot finder and status filter, and publishing with the full-window live view and its link. It needs WebGL, which headless Chrome provides in software.

## Office logic

`python3 tests/logic_test.py` checks receipts and post-dated cheques, TDS on associate payments, traveller vouchers, the ledgers, the Excel plot list with boundaries and road charges, expense heads, the booking discount choice, and backup and restore. It also opens every office page, report, voucher form and master-data form and fails on any script error.
