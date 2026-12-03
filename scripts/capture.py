"""Capture an actual public webpage or a selected element for a teaching slide."""
import argparse
import base64
from pathlib import Path

from PIL import Image
from playwright.sync_api import TimeoutError as PlaywrightTimeout, sync_playwright


DISMISS_SELECTORS = [
    'button[aria-label*="close" i]',
    'button[aria-label*="关闭"]',
    '[class*="close-btn" i]',
    '[class*="modal-close" i]',
    '[class*="close-icon" i]',
]
DISMISS_TEXTS = ["暂不登录", "以后再说", "我知道了", "跳过", "关闭"]


def launch_browser(playwright, channel, headed):
    channels = ["msedge", "chrome", None] if channel == "auto" else [None if channel == "chromium" else channel]
    last_error = None
    for candidate in channels:
        options = {"headless": not headed}
        if candidate:
            options["channel"] = candidate
        try:
            return playwright.chromium.launch(**options), candidate or "chromium"
        except Exception as error:
            last_error = error
    raise RuntimeError(f"Unable to launch browser ({channel}): {last_error}")


def dismiss_popups(page):
    for selector in DISMISS_SELECTORS:
        try:
            loc = page.locator(selector).first
            if loc.is_visible(timeout=400):
                loc.click(timeout=1000)
                page.wait_for_timeout(250)
        except Exception:
            pass
    for label in DISMISS_TEXTS:
        try:
            loc = page.get_by_role("button", name=label).first
            if loc.is_visible(timeout=300):
                loc.click(timeout=1000)
                page.wait_for_timeout(250)
        except Exception:
            pass


def crop_to_aspect(path, aspect_text):
    w_ratio, h_ratio = map(float, aspect_text.split(":", 1))
    target_ratio = w_ratio / h_ratio
    with Image.open(path) as img:
        w, h = img.size
        current_ratio = w / h
        if abs(current_ratio - target_ratio) < 0.03:
            return
        if current_ratio > target_ratio:
            new_w = round(h * target_ratio)
            left = max(0, (w - new_w) // 2)
            box = (left, 0, left + new_w, h)
        else:
            new_h = round(w / target_ratio)
            box = (0, 0, w, min(h, new_h))
        img.crop(box).save(path)


def capture(args):
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser, used_channel = launch_browser(playwright, args.channel, args.headed)
        try:
            page = browser.new_page(
                viewport={"width": args.width, "height": args.height},
                device_scale_factor=args.scale,
                locale="zh-CN",
            )
            response = page.goto(args.url, wait_until="domcontentloaded", timeout=60000)
            if response and response.status >= 400:
                raise RuntimeError(f"HTTP {response.status}: {page.url}")
            if args.wait_ms > 0:
                page.wait_for_timeout(args.wait_ms)
            if args.dismiss:
                dismiss_popups(page)
            target = page.locator(args.selector).first if args.selector else page
            if args.selector:
                target.wait_for(state="visible", timeout=20000)
                target.scroll_into_view_if_needed()
            if args.wait_for:
                page.get_by_text(args.wait_for, exact=False).first.wait_for(state="visible", timeout=20000)
            # Never hang indefinitely on broken or blocked third-party webfonts.
            page.evaluate(
                "() => Promise.race([document.fonts.ready, new Promise(resolve => setTimeout(resolve, 5000))])"
            )
            try:
                target.screenshot(path=str(args.output), animations="disabled", timeout=30000)
            except PlaywrightTimeout:
                # Fallback to CDP screenshot when Playwright waits forever on font/paint signals.
                cdp = page.context.new_cdp_session(page)
                params = {"format": "png"}
                if args.selector:
                    box = target.bounding_box()
                    if box:
                        params["clip"] = {
                            "x": box["x"],
                            "y": box["y"],
                            "width": box["width"],
                            "height": box["height"],
                            "scale": args.scale,
                        }
                shot = cdp.send("Page.captureScreenshot", params)
                args.output.write_bytes(base64.b64decode(shot["data"]))
            if args.aspect:
                crop_to_aspect(args.output, args.aspect)
            print(page.title(), page.url, f"channel={used_channel}", args.output, sep="\n")
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--selector", help="CSS selector of the relevant UI region")
    parser.add_argument("--wait-for", help="Visible text that confirms the intended state")
    parser.add_argument("--wait-ms", type=int, default=1200, help="Extra settle delay after DOM load (ms)")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--scale", type=float, default=1.5, help="Device scale factor")
    parser.add_argument("--channel", default="auto", help="auto, msedge, chrome or chromium")
    parser.add_argument("--headed", action="store_true", help="Launch visible browser (helps sites that stall in headless)")
    parser.add_argument("--dismiss", action="store_true", help="Attempt to close common promotional/login modals first")
    parser.add_argument("--aspect", help="Optional crop aspect ratio such as 16:9")
    capture(parser.parse_args())
