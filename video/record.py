"""Record the demo walk-through of the banking agent's page, and log when each thing happens.

Usage: python -I record.py OUT_DIR
Writes OUT_DIR/raw.webm, OUT_DIR/events.json (seconds from the start of the video)
and OUT_DIR/card.png (the closing card).
"""
import json, shutil, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:8001/"
VIEW = {"width": 1920, "height": 928}   # the video frame; a band for captions is added below it
ZOOM = 1.6                              # the page is laid out 1200 pixels wide, then enlarged

# A visible pointer: headless recordings have none.
CURSOR = """
(() => {
  const add = () => {
    if (document.getElementById('__cursor')) return;
    const c = document.createElement('div');
    c.id = '__cursor';
    c.innerHTML = '<svg width="22" height="28" viewBox="0 0 22 28"><path d="M2 2 L2 22 L7.5 17 L11 25.5 L14.5 24 L11 15.8 L18.5 15.8 Z" fill="#14213D" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, { position: 'fixed', left: '-40px', top: '-40px', zIndex: 2147483647, pointerEvents: 'none' });
    document.documentElement.appendChild(c);   // outside the zoomed body, so it sits at screen coordinates
    const ring = document.createElement('div');
    Object.assign(ring.style, { position: 'fixed', width: '34px', height: '34px', marginLeft: '-17px', marginTop: '-17px', borderRadius: '50%',
      border: '3px solid #0B6E69', opacity: 0, zIndex: 2147483646, pointerEvents: 'none', transition: 'opacity .45s, transform .45s' });
    document.documentElement.appendChild(ring);
    document.addEventListener('mousemove', (e) => { c.style.left = e.clientX - 2 + 'px'; c.style.top = e.clientY - 2 + 'px'; }, true);
    document.addEventListener('mousedown', (e) => {
      ring.style.transition = 'none'; ring.style.left = e.clientX + 'px'; ring.style.top = e.clientY + 'px';
      ring.style.opacity = 1; ring.style.transform = 'scale(.5)';
      requestAnimationFrame(() => requestAnimationFrame(() => { ring.style.transition = 'opacity .45s, transform .45s'; ring.style.opacity = 0; ring.style.transform = 'scale(1.4)'; }));
    }, true);
  };
  const start = () => { document.body.style.zoom = '__ZOOM__'; add(); };
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
})();
""".replace("__ZOOM__", str(ZOOM))

events, errors = {}, []
t0 = None
pointer = [VIEW["width"] / 2, VIEW["height"] / 2]


def mark(name):
    events[name] = round(time.monotonic() - t0, 2)
    print(f"{events[name]:7.2f}  {name}", flush=True)


def glide(page, x, y, ms=700):
    steps = max(8, ms // 16)
    x0, y0 = pointer
    for i in range(1, steps + 1):
        f = i / steps; f = f * f * (3 - 2 * f)       # ease in and out
        page.mouse.move(x0 + (x - x0) * f, y0 + (y - y0) * f)
        page.wait_for_timeout(16)
    pointer[:] = [x, y]


def click(page, locator, ms=700):
    locator.scroll_into_view_if_needed()
    box = locator.bounding_box()
    glide(page, box["x"] + min(box["width"] / 2, 60 * ZOOM), box["y"] + box["height"] / 2, ms)
    page.wait_for_timeout(200)
    page.mouse.down(); page.mouse.up()


def type_into(page, locator, text):
    click(page, locator, 500)
    locator.press_sequentially(text, delay=40)


def scroll_to(page, locator, offset=90, wait=1100):
    y = page.evaluate("([el, off]) => el.getBoundingClientRect().top + window.scrollY - off", [locator.element_handle(), offset * ZOOM])
    page.evaluate("(y) => window.scrollTo({ top: y, behavior: 'smooth' })", y)
    page.wait_for_timeout(wait)


def wait_text(page, text, timeout=420):
    page.get_by_text(text).first.wait_for(timeout=timeout * 1000)


def clean(page, where):
    shown = page.locator("#panel").inner_text()
    for bad in ("[object", "null", "undefined", "NaN", "false"):
        assert bad not in shown, f"{where}: '{bad}' shown on the page"


with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport=VIEW, record_video_dir=str(OUT / "tmp"), record_video_size=VIEW)
    context.add_init_script(CURSOR)
    page = context.new_page()
    t0 = time.monotonic()
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    page.on("pageerror", lambda e: errors.append(str(e)))

    page.goto(BASE); wait_text(page, "Try the sample application", 30)
    page.mouse.move(*pointer)
    mark("start_shown"); clean(page, "start")
    page.wait_for_timeout(7000)
    glide(page, 330 * ZOOM, 260 * ZOOM, 1200)
    page.wait_for_timeout(1500)

    # Clean sample: read, check, stop for the officer.
    mark("click_clean"); click(page, page.get_by_role("button", name="Try the sample application"))
    wait_text(page, "Officer's decision"); mark("decision_shown"); clean(page, "decision")
    page.wait_for_timeout(2500)
    scroll_to(page, page.get_by_text("UAE limits and the lender's checks"), 20, 1500); mark("checks_shown")
    glide(page, 760 * ZOOM, 300 * ZOOM, 1500); page.wait_for_timeout(2500)
    glide(page, 760 * ZOOM, 420 * ZOOM, 1500); page.wait_for_timeout(5500)
    scroll_to(page, page.get_by_text("Officer's decision"), 40); mark("officer_form")
    type_into(page, page.get_by_label("Loan officer"), "Sam Officer")
    type_into(page, page.get_by_label("Reason"), "Stable salary, well within the limits")
    page.wait_for_timeout(400)
    mark("click_approve"); click(page, page.get_by_role("button", name="Approve"))
    wait_text(page, "Audit trail", 30); mark("approved_shown"); clean(page, "approved")
    page.wait_for_timeout(1200)
    scroll_to(page, page.get_by_text("Audit trail"), 120, 1500)
    page.wait_for_timeout(3000)

    # Tampered statement: stop for a person.
    mark("click_another"); click(page, page.get_by_role("button", name="Start another application"))
    wait_text(page, "Try a tampered bank statement", 30); page.wait_for_timeout(1500)
    mark("click_tampered"); click(page, page.get_by_role("button", name="Try a tampered bank statement"), 1000)
    wait_text(page, "Problems found"); mark("review_shown"); clean(page, "review")
    page.wait_for_timeout(1000)
    scroll_to(page, page.get_by_text("Problems found"), 60, 1500)
    glide(page, 500 * ZOOM, 160 * ZOOM, 1200); page.wait_for_timeout(7000)
    mark("values_shown"); scroll_to(page, page.get_by_text("Payslip, as read"), 30, 1800)
    page.wait_for_timeout(2500)
    scroll_to(page, page.get_by_role("heading", name="Transactions"), 30, 1800)
    page.wait_for_timeout(2500)
    scroll_to(page, page.get_by_text("Your review"), 40)
    mark("review_form")
    type_into(page, page.get_by_label("Reviewer"), "Kim Reviewer")
    type_into(page, page.get_by_label("Reason"), "Closing balance was altered")
    page.wait_for_timeout(400)
    mark("click_decline"); click(page, page.get_by_role("button", name="Decline the application"))
    wait_text(page, "Audit trail", 30); mark("declined_shown"); clean(page, "declined")
    page.wait_for_timeout(1200)
    scroll_to(page, page.get_by_text("Audit trail"), 120, 1500)
    page.wait_for_timeout(3000)
    mark("end")

    video = page.video
    context.close()
    shutil.move(video.path(), OUT / "raw.webm")
    shutil.rmtree(OUT / "tmp", ignore_errors=True)

    card = browser.new_page(viewport={"width": 1920, "height": 1080})
    for name in ("title", "card"):
        card.set_content((Path(__file__).parent / f"{name}.html").read_text(encoding="utf-8"))
        card.screenshot(path=str(OUT / f"{name}.png"))
    browser.close()

(OUT / "events.json").write_text(json.dumps(events, indent=1))
print("browser errors:", errors or "none")
