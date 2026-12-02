"""Capture an actual public webpage or a selected element for a teaching slide."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright


def capture(args):
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.channel)
        page = browser.new_page(viewport={"width": args.width, "height": args.height},
                                device_scale_factor=1.5, locale="zh-CN")
        response = page.goto(args.url, wait_until="domcontentloaded", timeout=60000)
        if response and not response.ok:
            raise RuntimeError(f"HTTP {response.status}: {page.url}")
        target = page.locator(args.selector) if args.selector else page
        if args.selector:
            target.wait_for(state="visible")
            target.scroll_into_view_if_needed()
        if args.wait_for:
            page.get_by_text(args.wait_for, exact=False).first.wait_for(state="visible")
        page.evaluate("document.fonts.ready")
        target.screenshot(path=str(args.output), animations="disabled", timeout=45000)
        print(page.title(), page.url, args.output, sep="\n")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    parser.add_argument("--selector", help="Unique CSS selector of the relevant UI region")
    parser.add_argument("--wait-for", help="Visible text that confirms the intended state")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--channel", default="chrome", help="chrome, msedge or chromium")
    capture(parser.parse_args())
