"""Run with make check. Set CHECK_FLOOR=1 to require a real prefixed forge."""

import os
import shutil
import socket
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright, expect

shots = Path(".local/screenshots")
shots.mkdir(parents=True, exist_ok=True)
licensed = Path("public/fonts/Cartridge-Bold.woff2").is_file()


@contextmanager
def server():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = str(listener.getsockname()[1])
    url = "http://localhost:" + port
    proc = subprocess.Popen(
        [os.environ["CADDY"], "run", "--config", "Caddyfile"],
        env=dict(os.environ, PORT=port),
    )
    try:
        for _ in range(150):
            if proc.poll() is not None:
                raise RuntimeError("Caddy exited")
            try:
                with urlopen(url, timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise TimeoutError(url)
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def check_page(page, url, width, height, theme):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(url + "/?theme=" + theme)
    page.evaluate("document.fonts.ready")
    expect(page.locator("html")).to_have_attribute("data-theme", theme)
    expect(page.locator("h1")).to_have_text("SHOWRUNNER")
    if licensed:
        expect(page.locator("h1")).to_have_class("wordmark loaded")
        assert page.evaluate(
            """[...document.fonts].some(f => f.family==="Cartridge" && f.weight==="700" && f.status==="loaded")"""
        )
    expect(page.locator("h1 svg")).to_have_count(0)
    assert page.evaluate("""()=>{
      const box=s=>document.querySelector(s).getBoundingClientRect();
      return document.documentElement.scrollWidth===innerWidth &&
        box('h1').width >= document.querySelector('h1').scrollWidth-1 &&
        (box('.id').right < box('nav').left || box('.id').bottom < box('nav').top) &&
        box('nav').right <= innerWidth &&
        parseFloat(getComputedStyle(document.querySelector('nav a')).fontSize) >= 16 &&
        [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].every(h=>getComputedStyle(h).fontFamily.startsWith('Cartridge')) &&
        box('.meta span:first-child').right < box('.meta span:last-child').left &&
        document.images[0].naturalWidth===1942 &&
        getComputedStyle(document.images[0]).filter==='none';
    }"""), (width, theme)
    page.screenshot(path=shots / f"{width}-{theme}.png", full_page=True)
    page.locator("#theme").evaluate(
        "(el, theme)=>localStorage.setItem('showrunner-appearance',theme)", theme
    )
    page.get_by_role("link", name="The series").focus()
    page.keyboard.press("Enter")
    expect(page).to_have_url(url + "/series/")
    assert page.reload().ok
    expect(page.locator("h1")).to_contain_text("Production")
    expect(page.locator("html")).to_have_attribute("data-theme", theme)
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
    page.screenshot(path=shots / f"series-{width}-{theme}.png", full_page=True)
    page.get_by_role("button", name="Read the teaser").focus()
    page.keyboard.press("Enter")
    read = page.locator("#read")
    dialog = page.get_by_role("dialog", name="The Party")
    expect(dialog.locator("button")).to_be_focused()
    assert dialog.evaluate(
        "d=>d.scrollWidth===d.clientWidth && d.scrollHeight>d.clientHeight"
    )
    page.screenshot(path=shots / f"dialog-{width}-{theme}.png")
    page.keyboard.press("End")
    page.wait_for_function("()=>document.querySelector('dialog').scrollTop>0")
    page.keyboard.press("Escape")
    expect(read).to_be_focused()
    page.keyboard.press("Enter")
    assert dialog.evaluate("d=>d.scrollTop===0")
    dialog.locator("button").click()
    expect(read).to_be_focused()
    print(width, theme, "layout and keyboard passed")


with server() as url, sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM") or shutil.which("chromium")
    )
    page = browser.new_page()
    page.set_default_timeout(4500)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    for host in ("localhost", "127.0.0.1", "[::1]"):
        alias = url.replace("localhost", host)
        page.goto(alias + "/?theme=light")
        expect(page).to_have_url(alias + "/?theme=light")
        expect(page.locator("h1")).to_have_text("SHOWRUNNER")
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        page.reload()
        expect(page.locator("main article, #read")).to_have_count(0)
        expect(page.locator("footer")).to_be_visible()
        assert page.locator("figure img").evaluate("img => img.naturalWidth === 1942")
    page.goto(url)
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    page.locator("#theme").click()
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    for w, h in [(360, 780), (768, 1024), (1440, 900)]:
        for theme in ("dark", "light"):
            check_page(page, url, w, h, theme)
    page.goto(url + "/?theme=light")
    page.locator("#theme").click()
    assert "theme=" not in page.url
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    assert not errors, errors

    fallback = browser.new_page()
    fallback.add_init_script(
        "Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})"
    )
    fallback.route("**/*.woff2", lambda route: route.abort())
    fallback.goto(url + "/?theme=light")
    expect(fallback.locator("h1")).to_have_text("SHOWRUNNER")
    expect(fallback.locator("h1")).to_be_visible()
    fallback.locator("#theme").click()
    expect(fallback.locator("html")).to_have_attribute("data-theme", "dark")
    print("Storage unavailable and font fallback passed")
    if os.getenv("CHECK_FLOOR") == "1":
        page.locator('a[href="/cutting-floor/"]').click()
        expect(page.locator("main")).to_contain_text("Production slate")
        page.goto(url + "/cutting-floor/moist/showrunner/issues/1")
        expect(page.locator("main")).to_contain_text("Ideally?")
        assert page.reload().ok
        expect(page.locator("main")).to_contain_text("We need a television show")
        assert page.evaluate(
            "[...document.styleSheets].some(s=>s.href?.includes('/cutting-floor/static/') && s.cssRules.length)"
        )
        page.goto(url + "/cutting-floor/login")
        assert any(
            c["name"] == "floor" and c["path"].startswith("/cutting-floor")
            for c in page.context.cookies()
        )
        print("Real studio, deep URL, reload, CSS and cookie path passed")
    else:
        print(
            "Forge integration skipped. Set CHECK_FLOOR=1 with an isolated Moist instance."
        )
    browser.close()
