# Capital Pride Infra Projects application prototype (demo)

Clickable demo of the Capital Pride Infra Projects application: the office web app, the directors and associates app, the customer app and a sample joining form.

**Current version: 2.16** (see `CHANGELOG.md`)

This repository is private. The demo is not published anywhere. Open `index.html` through a local web server to use it (see "Run it on your computer").

## This is a demo

- Every name, mobile number, amount and record in it is made up. Sample mobile numbers start with 5, which is not a mobile series in India, so they cannot be dialled.
- Nothing is sent. WhatsApp, phone calls, the phone's share list and posting pages are not opened from the demo. The buttons work inside the app and say that nothing was sent. This is one switch in `index.html` (`LIVE_LINKS`), which stays off in the demo.
- The joining form collects nothing. It has no text boxes and no uploads. The applicant is made up by the app and the pictures are the sample images in `samples/`. No Aadhaar, PAN, bank, nominee or document details are asked for or stored.
- Do not type real personal details anywhere in the demo. The office Master data forms still have boxes for such details and carry a warning.
- What you enter is saved in your browser on that device, under its own storage key (`capital-pride-demo-data-v1`), separate from any other demo. It is not shared between devices or people. Settings > Rules > Reset to the sample data starts fresh.

## Plot sizes, units and prices

- Open plots are priced per sq.yd; villas and apartments per sq.ft. 1 sq.yd = 9 sq.ft.
- When a layout drawing or a plot sheet is imported, each size is kept exactly as written, with its unit, and converted to the project's unit for pricing. `100 SY` and `900 SFT` both become 100 sq.yd.
- A size is priced only when its unit is clear and the size is plausible. If the unit is missing, unclear or conflicting, or the size is implausible or absent, the plot gets no price and waits for review.
- A size guessed from the outline on a drawing is shown as a hint only. It is never priced.
- A plot waiting for review cannot be blocked or booked from any screen. It is unlocked only by **Confirm area** on that one plot, with a value and a unit entered. There is no way to confirm several plots at once. Editing the facing or block label does not confirm or change the area.
- An import never changes a plot that is blocked, booked, sold, registered or under mortgage, and never changes a booking or a receipt. An area confirmed by hand is not changed by a later import.
- A project with no plot that can be booked shows "No bookable plots" with a button back to the layout review.

## Run it on your computer

```
python3 -m http.server 8000
```

Then open `http://localhost:8000/` in Chrome. The layout reader needs the page to be served this way; it does not work from a file opened directly.

## Tests

```
pip install playwright pillow
python3 tests/run_tests.py
```

The tests open the demo in headless Chrome, block every request that is not to the local server, and check the unit conversion, the review and confirm rules, repeated imports, the booking entry points, the joining flow (including that nothing is sent), the upgrade of older saved data, notifications, Reminders, the customer view and a receipt with its PDF. See `tests/README.md` for what each test covers and what the tests cannot show.

## Files

Keep all of these next to `index.html`.

- `index.html`: the whole demo.
- `logo.png`, `logo-dark.png`: the logo for the top bar (symbol on the left, name on the right), for light and dark mode.
- `logo-stack.png`, `logo-stack-dark.png`: the logo as supplied (symbol above the name), used on receipts, PDFs and the joining and sign-in screens.
- `logo-mark.png`, `logo-dark-mark.png`: the symbol alone, used for screen notifications.
- `samples/`: the sample pictures used by the joining form (three illustrated applicant pictures and a sample document card marked "not a real ID").
- `ocr/`: the text reader used to read plot numbers and sizes from layout drawings (Tesseract.js, Apache 2.0 licence).
- `bonanza-goa-bg.jpg`, `bonanza-goa-sea.png`: the banner picture for the sample Year-end Bonanza and the mask for its wave animation.
- `sw.js`: lets follow-up alarms show as screen notifications.
- `tests/`: the browser tests and the two synthetic layout drawings they use.

## Notes for testers

- Click the profile circle at the right end of the top bar to switch between the office app, the associate app, the customer app and the joining form.
- Receipts: the Print button opens the printer dialog, and "Save as PDF" downloads the receipt.
- The page loads a web font and the PDF library from public CDNs. Without internet the demo still works, in a fallback font and without "Save as PDF".
