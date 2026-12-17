"""Render images/cover.png (1280x640) and images/banners/*.png (1280x150) from docs/brand.html."""
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=2)
    pg.goto((ROOT / "docs/brand/brand.html").as_uri()); pg.wait_for_timeout(800)
    pg.locator("#cover").screenshot(path=str(ROOT / "images/cover.png"))
    for el in pg.locator(".ban").all():
        n = el.get_attribute("id")[3:]
        name = re.sub(r"[^a-z0-9]+", "-", el.locator(".bt").inner_text().lower()).strip("-")
        el.screenshot(path=str(ROOT / f"images/banners/{n}-{name}.png"))
    b.close()
print("rendered")
