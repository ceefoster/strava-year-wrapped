"""Shared: open the built page in headless Chromium at 1080x1920 in render mode."""
import os, glob

def open_page(pw, html_path, wait_ms=900):
    tries = [None] + [p for p in ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
                                  *glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux/chrome'))] if os.path.exists(p)]
    last = None
    for exe in tries:
        try:
            b = pw.chromium.launch(executable_path=exe, args=['--disable-gpu', '--font-render-hinting=none']) if exe else pw.chromium.launch()
            break
        except Exception as e:
            last = e
    else:
        raise SystemExit(f'no headless Chromium found ({last}); install playwright browsers or skip videos')
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto('file://' + os.path.abspath(html_path) + '?render=1')
    pg.wait_for_timeout(wait_ms)
    pg.evaluate('document.fonts.ready')
    return b, pg, errs
