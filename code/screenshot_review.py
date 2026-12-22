# -*- coding: utf-8 -*-
"""用 Playwright 给分镜审核页截图（本地检查 / 生成整页长图）"""
from playwright.sync_api import sync_playwright

html_path = r"C:\AI\3Danimation\image\storyboard\review.html"
out_path = r"C:\AI\3Danimation\image\storyboard\review_screenshot.png"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
    page.goto("file:///" + html_path.replace("\\", "/"))
    page.wait_for_timeout(2500)
    page.screenshot(path=out_path, full_page=True)
    print("saved", out_path)
    # 同时截一张移动端首屏做响应式检查
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mobile.goto("file:///" + html_path.replace("\\", "/"))
    mobile.wait_for_timeout(2000)
    mobile.screenshot(path=out_path.replace("review_screenshot", "review_mobile"), full_page=False)
    # 检查是否有横向滚动
    sw = mobile.evaluate("document.documentElement.scrollWidth")
    print("mobile scrollWidth:", sw)
    browser.close()
