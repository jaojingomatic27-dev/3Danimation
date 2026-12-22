# -*- coding: utf-8 -*-
"""用 Playwright 给分镜审核页截图（默认 v2：image/storyboard_v2/review.html）"""
import os
import sys
from playwright.sync_api import sync_playwright

SUB = sys.argv[1] if len(sys.argv) > 1 else "storyboard_v2"
html_path = os.path.join(r"C:\AI\3Danimation\image", SUB, "review.html")
out_path = os.path.join(r"C:\AI\3Danimation\image", SUB, "review_screenshot.png")

url = "file:///" + html_path.replace("\\", "/")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
    page.goto(url)
    page.wait_for_timeout(2500)
    page.screenshot(path=out_path, full_page=True)
    print("saved", out_path)
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mobile.goto(url)
    mobile.wait_for_timeout(2000)
    mobile.screenshot(path=out_path.replace("review_screenshot", "review_mobile"), full_page=False)
    print("mobile scrollWidth:", mobile.evaluate("document.documentElement.scrollWidth"))
    browser.close()
