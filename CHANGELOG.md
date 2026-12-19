# Changelog

Every update to this demo is listed here with its version number.
The current version is also shown at the bottom of every screen.

## Version 2.25 - 19 Dec 2026
Office logic brought in line with the other build of this app (its Versions 7.6 to 8.6). The interface is not changed: the top bar, the Overview, the pop-ups, the colours and the 360° studio are as they were. The new fields and tables below appear inside the existing pages.
- Receipts: the associate's name is no longer printed on a client receipt or its PDF; the administrator sees it in a separate box that is not printed. Receipts and vouchers print on A5; ledgers and reports stay on A4 landscape.
- Client ledger: the printed header lists the rate, unit cost, extra charges, discount and net cost. The associate's name is not printed.
- Post-dated cheques: a required Cheque date on client receipts and on the booking amount; every cheque goes on the cheque clearance list in Reminders; reminders from 7 days before the date; Remind, Cleared and Bounced. A bounced cheque is taken back out of the client ledger.
- Associate payment: 5% TDS only on Commission; Incentives and Bonanza are paid in full. The Travel category is removed; travel goes through the traveller vouchers, which now count for the associate.
- Ledgers: totals at the top of the associate eligibility and payment ledgers. The Traveller, Investor, Landlord, Middleman, Office staff, Site, Office and General expenses ledgers now list their saved vouchers with totals and Print. Plots position report by project, plot by plot.
- New booking: a Direct booking associate panel, and a choice of where a discount is deducted from (company account or the direct associate's commission).
- New project from Excel: the company column format (S.No., Plot Number, Square Yards, Plot Facing, North, East, South, West, Status), a real Excel format to download, boundaries shown in the plot details, and extra charges for plots on a 100 ft or 60 ft road. The rule from Version 1.0 still applies: a size is priced only when its unit is clear, otherwise the plot waits for Confirm area.
- Typed text: single-line text fields put what is typed into capital first letters; references, cheque numbers, PAN, IFSC, e-mail, IDs, vehicle numbers and search boxes are left as typed. The 360° studio's text boxes are left as typed.
- Master data, Expense heads: Add category for site, general and office expenses.
- Settings, Rules, Saved data: Download backup and Restore backup. A reset to the sample data downloads a backup first. A backup made by another app is refused.
- Not brought across: the full joining form. Joining here stays sample-only with fictional details, as set in Version 1.0. The layout drawing fix of the other build's Version 8.7 was already here since Version 1.0 in this app's own form.
- Tests: `tests/logic_test.py` checks this logic in a browser and opens every office page, report, voucher form and master-data form.

## Version 2.24 - 19 Dec 2026
- Overview: the cut-out around the Quick actions / Needs attention tabs is redrawn as one smooth outline. Before, it was made of separate pieces laid over the dark panel, which left small steps and faint edges where they met, most visible when zoomed in. Now the notch is cut out of the panel itself, so the page shows through and there is nothing to line up. The cut follows the tabs when their width changes.

## Version 2.23 - 19 Dec 2026
- Overview: the thin lines around the Quick actions / Needs attention tabs are gone. They showed at the top and at both sides of the tab cut-out when the browser or Windows display was zoomed (for example 110%, 125% or 150%); the joins now overlap so nothing shows at any zoom.

## Version 2.22 - 19 Dec 2026
- 360° studio, preview and live view: pinch with two fingers to zoom in and out on a phone, tablet or touch screen. While two fingers are down nothing is dragged, placed or selected. A trackpad pinch and the mouse wheel zoom as before, and the + and − buttons stay.

## Version 2.21 - 19 Dec 2026
360° studio reorganised, with more animation, a guided tour and a published live view.
- Layout: scenes with thumbnails across the top; a tool rail on the left in three groups (Mark, Text and media, Guide); the view in the middle; and a tabbed panel on the right. The whole studio fits one screen and uses the full width.
- The panel is in tabs, so nothing is one long list. With nothing selected: Layers, Scene, Tour, Guide. With an item selected: Content, Style, Position, Animate.
- A bar on the view for the selected item: move to the middle of the view, lay flat or face the viewer, duplicate, hide, lock, bring to front, send to back, delete.
- Position: arrow pad with a centre button, step size, and one-press 3D placement (face the viewer, on the ground, upright), then the fine X, Y, Z and depth sliders.
- Animation, now a tab of its own with live preview tiles: looping effects (pulse, heartbeat, bounce, float, swing, blink, glow, spin, and flow for road arrows) with three speeds; an opening animation when the scene opens (fade in, zoom in, drop in, rise up; boundaries can draw themselves on) with a wait time so items appear one after another; "Play the opening again"; and "Use for every item of this kind".
- Camera animation: a fly-in when the walk-through opens, a smooth zoom when changing scene, and a guided tour. In the Guide tab, turn the view and add it as a stop with a caption and a stay time; in the preview, Play moves the camera from stop to stop across scenes. Touching the view stops it.
- Visitor view: find a plot (the camera flies to it and opens its card), status chips that show only Available, Blocked, Booked or Sold plots, a compass needle, full screen and a help card.
- Publish: keeps a copy of the walk-through and opens the live view full screen, with the logo and no editing tools. Later edits are marked "Unpublished changes" and the live view keeps showing the published copy until Publish is pressed again. "Open live view" and "Copy link" reopen it; the link ends in `#tour`.
- In this prototype the published copy is kept in this browser, so the link opens the live view on this device only. A link that works for customers on any device needs the live server.

## Version 2.20 - 19 Dec 2026
360° studio rebuilt on a true spherical viewer (Projects, then 360° view). The viewer, the item kinds and the 3D placement are ported from the tour studio in the Capital Pride website backup (React Three Fiber) to plain three.js, so they run inside this single-page app with no build step.
- Real 360° view: a 2:1 panorama is wrapped on a sphere. Drag to look around in every direction, scroll to zoom, arrow keys to turn.
- Ten item kinds, as in the website studio: boundary (area outline), plot tag, 3D text, logo / image, road arrow (straight, left, right, U-turn), location pin, amenity icon, info card, scene jump and measure line. Pick one, then click in the view to place it.
- 3D placement for every item: turn and tilt, size, "lay flat in 3D space" with X, Y and Z axis rotation and depth, plus "Lay on the ground" and "Stand upright".
- Text style: font (eight fonts), size, weight, letter spacing, text, background and accent colours, background opacity, uppercase and shadow.
- Walk-through settings: slow auto-rotate for visitors, compass, and colour grading (brightness, contrast, saturation, vibrance, warmth, tint).
- Kept from Version 2.19: animations with three speeds, arrow buttons and arrow keys for exact moves, lock, hide from visitors, bring to front and send to back, duplicate, the Layers list, undo and redo, and saving in the browser.
- Plot tags stay linked to this app's own plots: the tag shows the live status, and the visitor card shows size, facing and price, with Start booking for a plot that can be booked.
- Preview shows the visitor view: scene navigation, status legend and detail cards.
- New files: `vendor/three-tour.min.js` (three.js, MIT licence, loaded only when the studio is opened) and `tour/aerial.jpg` (the sample panorama from the website backup). `tests/tour_test.py` checks the studio in a browser.
- Not carried over from the website studio: sign-in, saving tours on a server, private photo storage and publishing. Those need the live server; here the walk-through is saved in the browser and an uploaded photo is not kept after the page is closed. Call and WhatsApp buttons and outside links on cards are left out because this demo opens no outside links.

## Version 2.19 - 19 Dec 2026
360° view studio (Projects, then 360° view). The earlier 360° page could place markers, text, images and arrows; it is now a full management screen.
- Project boundary: press Boundary, click each corner on the view, then Finish. Corners can be dragged, added or removed (double-click), and the boundary has a name, details, line and fill colours, thickness, fill strength and a dashed option.
- Animations for every item: pulse, bounce, float, blink, glow or spin for markers, text, images and arrows; moving dashes, pulse or blink for boundaries; three speeds. They stop for people who have asked their device for reduced motion.
- X, Y and Z: arrow buttons move the selected item left, right, up and down with a fine, normal or large step; X and Y can also be typed; Farther and Nearer change the depth (size). The keyboard arrow keys do the same, and items can still be dragged.
- Also added: rotation, colours and visibility strength for each item; bring to front and send to back; duplicate; lock in place; hide from the preview; a Layers list of everything on the scene; undo and redo; and scene settings (name, 360° photo, sky and ground colours, slow self-rotation with speed, the opening view, delete scene).
- The walk-through is now saved in the browser with the rest of the demo data. Uploaded photos and pictures are still not kept after the page is closed.
- The sample Main entrance scene has a boundary and two animated markers to show what is possible.

## Version 2.18 - 19 Dec 2026
- Overview: the four top cards can be clicked. Bookings opens a pop-up with the total value, this month's bookings, the amount received and every booking with its share received. Collected opens the Collections pop-up. Plots available opens the available plots. Commission to pay opens a pop-up with the amount to pay, earned and already paid, and each associate's amount, with a Pay out button.
- The Blocked, Available and Booked tiles and the Pay out button inside the cards keep their own actions.

## Version 2.17 - 19 Dec 2026
- Recent activity pop-up redesigned. Each row shows the customer's name, the plot and project, a coloured label for what happened (Blocked, Booked, Sold, Cancelled, Released, Edited) and who did it. Rows are grouped under Today and Earlier, and the list shows the latest six changes. The "held until" time is in the Blocked plots pop-up.
- Pop-ups no longer show an old-style scroll bar on short screens.

## Version 2.16 - 19 Dec 2026
- Announcements and Social media moved out of the Home drop-down to a megaphone button in the top bar, beside settings and the bell, so they are one click away from every office page. The button is highlighted while you are on either page.
- Home is now a plain button that goes straight to the Overview, with no drop-down.
- Announcements has its own megaphone icon; the bell now means notifications only.

## Version 2.15 - 19 Dec 2026
- The Collections and Activity buttons now stay in the top bar on every office page, not only on the Overview. They open the same pop-ups from wherever you are.
- Top bar on narrower windows (below about 1340 px wide): Collections and Activity shrink to round icon buttons and the menu tightens, so the Create button and the profile circle are no longer pushed off the right edge.

## Version 2.14 - 19 Dec 2026
- Collections and Activity (top right) now open as a pop-up over the Overview instead of replacing the lower panel. Collections shows collected so far, this month and still to collect, the month-by-month chart, and buttons for the table view and for recording a receipt. Activity shows the latest changes as a timeline. Close with the cross, the Esc key or a click outside; on a phone the pop-up slides up from the bottom.
- Plots available card: the Blocked, Available and Booked tiles can be clicked. Each opens a pop-up: available plot numbers by project (clicking a number starts that plot's booking), who each blocked plot is held for and until when, and the bookings with amount and share received. The three can be switched inside the pop-up.
- Plots available card: the "Open projects" button is removed. Projects stay reachable from the Projects menu, the Plot availability tile and the Available pop-up.

## Version 2.13 - 19 Dec 2026
- Overview, Quick actions: clearer tiles. Each action has its own round coloured icon, the live figure (plots that can be booked, payments due, plots blocked, projects, joining requests, commission to pay) is shown large on the right, titles are in small spaced capitals, and the tiles are a lighter blue on a deeper navy panel so they stand out. Same eight actions in the same order; the icons themselves are unchanged.

## Version 2.12 - 19 Dec 2026
- Overview, Quick actions: the tiles are back to the dark navy style of Version 2.10. The orange tiles from Version 2.11 are removed.

## Version 2.11 - 19 Dec 2026
- Overview, Quick actions: the eight tiles are now orange, the orange of the logo, with navy text and a navy icon badge, so they stand clear of the dark panel instead of blending into it.

## Version 2.10 - 19 Dec 2026
- Overview, Quick actions: back to the Version 2.8 arrangement of eight tiles in two rows. The three colour-coded groups from Version 2.9 are removed.

## Version 2.9 - 19 Dec 2026
- Overview, Quick actions: the tiles are now easy to tell apart. They are arranged in three groups side by side, each with its own heading and colour: Sales (orange), Money (green) and Team (blue).
- Sales: New booking, Block a plot, Plot availability. Money: Client receipt, Associate voucher, Statements and reports. Team: Add associate, Joining requests (new), Send an update.
- Each tile says in a few words what it does, and the live figure sits apart on the right as a small label, for example "62 available", "2 due now" or "1 new".

## Version 2.8 - 19 Dec 2026
- Overview: the dark panel is now a work area that opens on Quick actions, the things done many times a day, one click each: New booking, Client receipt, Block a plot, Plot availability, Add associate, Associate voucher, Statements and reports, and Send an update.
- Each quick action carries a live figure, for example how many plots can be booked, how many payments are due now, how many joining requests are waiting and how much commission is to be paid.
- Needs attention is the second tab of the same panel, with its count. It works as before; the tabs by type are removed, and the bell and the Reminders screen still list everything.

## Version 2.7 - 19 Dec 2026
- Overview, Needs attention list: no scroll bar is drawn any more. The list still scrolls with the mouse wheel, touch or the keyboard, and it fades out at the bottom when there are more rows below.

## Version 2.6 - 19 Dec 2026
- Top bar: Collections, Activity and Create now sit in the top bar, where the "Office web app" box used to be. Create is there on every office screen; Collections and Activity show on the Overview.
- Switching between the office app, the associate app, the customer app and the joining form moved to the profile circle at the right end of the top bar. Click it and choose.
- The Overview title row now has only the title. The separate "Send an update" bell is gone from it; Send an update is in the Create list.

## Version 2.5 - 19 Dec 2026
- Overview, Needs attention list: each row now shows only a name and one short line, for example "Sridhar Rao" and "EMI 6 of 12 · 4 days overdue", with the amount on the right where there is one. The long sentences and the status labels are gone from the list; the full details and the status still show on the card to the right when a row is chosen.
- The list's scroll bar is now a thin, quiet bar that matches the dark panel.

## Version 2.4 - 19 Dec 2026
- Overview: the shortcut buttons beside the title (New booking, Client receipt, Block a plot, Add associate) are removed to keep the title row clean. The same actions are in the Create button.

## Version 2.3 - 19 Dec 2026
- Menu is quicker to use with a mouse. Pointing at Home, Projects, Sales, Team or Accounts drops its list of pages down straight away, and clicking the option itself opens its first page in one click. On a touch screen a tap opens the list, as before.
- Overview has shortcuts on the title row for the most used actions: New booking, Client receipt, Block a plot, Add associate and Associate voucher. Narrower screens show the first few; the Create button still lists them all.

## Version 2.2 - 19 Dec 2026
- Overview no longer shows the same thing twice. The upper row and the lower panel now do different jobs.
- Upper row, where the business stands: Bookings (total value, how many, and the last six months as bars), Collected (with the share of bookings collected and what is still to collect), Plots available, and Commission to pay (what associates have earned on money received and not yet been paid, with a Pay out button).
- Lower panel, "Needs attention": one list of everything that needs doing now, most urgent first. It brings together overdue and due payments, plot blocks about to end, missed follow-ups and unconfirmed site visits, cheques to deposit, registrations coming due, new joining requests and birthdays. Tabs: All, Payments, Plot blocks, Other.
- Choosing an item opens it on the right with its own actions, for example Collect payment, Send reminder, Call and Statement for a payment, or Open plot for a block. Payments and registrations also show the amount due, paid so far and the balance.
- The Overdue and "Due in the next 30 days" cards and the filter row are removed, because the list covers them. Collections and Activity moved to the title row.

## Version 2.1 - 19 Dec 2026
- Overview fits one screen on a computer. Nothing needs scrolling: the figure cards, the filter row and the follow-ups panel are all visible at once, and the panel takes whatever height is left. Sizes ease down on shorter screens.
- On shorter screens the booking card drops its bottom row. The balance due, the statement button and an orange Add receipt tile sit inside the card instead.
- Collections and Activity are now two small buttons at the end of the filter row. What they open takes the place of the follow-ups panel, so the screen still does not scroll. Press the button again to bring the panel back.
- Overview now uses the full width of the sheet.
- On a phone or a narrow window the Overview scrolls as before.

## Version 2.0 - 18 Dec 2026

New look for the office web app.

- Full width: the app now sits on one white rounded sheet that fills the screen.
- Top bar: the logo, a dark pill menu, round tool buttons and the profile circle. The menu sits midway between the logo and the tools.
- Main options, then sub-options: the screen shows only Home, Projects, Sales, Team and Accounts. Clicking one opens a short list of its pages. The row of tabs that used to sit under the top bar is gone on a computer. The gear icon opens the settings pages the same way. On a phone the bottom menu and the tabs stay as they were.
- Home is now "Overview": a title row with one Create button (it opens the list of things you can create), four figure cards with a small chart each (Overdue, Due in the next 30 days, Collected, Plots available), one filter row (project, status, customer or client ID) and one dark panel for payment follow-ups.
- Follow-ups panel: the list is on the left and the chosen booking on the right, with the instalment due, paid so far, the balance after this instalment, an Add receipt tile, totals, and buttons for the statement, reminders and Record receipt.
- Collections by month and Recent activity open from two small buttons under the panel instead of always being on the screen. The plot status ring and the "Updates for office staff" list are no longer on Home; plot counts are on the Plots available card and updates are under Home > Announcements.
- Colours come from the logo: navy for the menu, the dark panel and text; blue for main buttons, the selected row and charts; orange for the current menu item, the active tab and highlights.
- Every other screen keeps its own content and takes the new top bar, full width, colours, rounded cards and pill buttons.

## Version 1.3 - 17 Dec 2026
- Top bar: on a computer the menu (Home, Projects, Sales, Team, Accounts) now sits in the centre of the bar, with the logo on the left and the Viewing box, bell and profile on the right.

## Version 1.2 - 17 Dec 2026
- Logo size: a little larger than in Version 1.1, between the Version 1.0 and Version 1.1 sizes, in the top bar, on the joining and sign-in screens and on receipts.

## Version 1.1 - 17 Dec 2026
- Logo size: the Capital Pride logo is smaller so it sits in proportion with the menu and the text. It is reduced in the top bar (on computer and phone), on the joining and sign-in screens and on receipts.

## Version 1.0 - 17 Dec 2026

First version of the Capital Pride Infra Projects demo. It has the office web app, the directors and associates app, the customer app and a sample joining form: live plot layout with blocking and booking, bookings with EMI plans, commission hierarchy, receipts and vouchers, the notification bell and Reminders, announcements and bonanza, social media sharing, documents, WhatsApp templates and the 360 degree project view.

Branding
- Capital Pride Infra Projects name, logo and navy, blue and orange colours on every screen, message template, receipt, PDF and file name.
- Director, associate and company IDs start with `CPI` (for example `CPI00009`).
- The demo keeps its data under its own storage key in the browser, separate from any other demo.

Layout import and pricing
- Sizes read from a layout drawing or a plot sheet keep their unit. The size is saved as written and converted to the project's unit for pricing, with 1 sq.yd = 9 sq.ft. `100 SY` and `900 SFT` are both saved as 100 sq.yd.
- A size is priced only when its unit is clear and the size is plausible. If the unit is missing, unclear or conflicting, or the size is implausible or absent, the plot has no price and waits for review, one plot at a time.
- A size guessed from the outline on a drawing is shown as a hint and is never priced. There is no way to confirm several plots at once.
- Plots waiting for review cannot be blocked or booked from the layout, the booking form, the associate app or anywhere else, and are left out of availability messages and the commission calculator.
- "Confirm area" is a separate action on one plot and needs a value and a unit. "Edit facing and block" no longer has an area box and does not change or confirm the area.
- An import never changes a plot that is blocked, booked, sold, registered or under mortgage, and never changes a booking or a receipt. An area confirmed by hand is not changed by a later import. Reading the same drawing again changes nothing.
- A project with no plot that can be booked shows "No bookable plots" and a button back to the layout review. Choosing such a project no longer stops the screen or keeps another project's plot.
- The layout screen has an "Area to confirm" filter with a count, and plots waiting for review are marked on the drawing.

Joining form
- Sample only. Every step says "Demo only. Nothing is sent."
- No text boxes and no uploads. The applicant is made up by the app and the pictures are the sample images in `samples/`.
- No Aadhaar, PAN, bank, nominee or document details are asked for, shown or stored. The office Joining requests screen shows the sample requests and can still approve, send back or reject them.
- Messages about joining are logged as "Not sent (demo)".
- Joining data saved in a browser by an earlier build of this prototype is replaced with sample data when the demo opens. Only the joining records, the associate created from an approved request and the related message log lines are changed.

Demo mode
- WhatsApp, phone calls, the phone's share list and posting pages are not opened. The buttons work inside the app and say that nothing was sent.
- Sample mobile numbers start with 5, so they are not real mobile numbers. The sample lead file uses made-up names and numbers.
- The Master data and lead forms carry a notice to use made-up details only.

Fix
- Joining requests: the section headings and their "Checked" tick boxes were hidden by a style clash, so a request could not be approved. They are shown again.

Tests
- Browser tests are in `tests/`. See `tests/README.md`.
