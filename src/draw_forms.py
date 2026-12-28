from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import Locator, sync_playwright

PAGE = Path("examples/login.html")
OUTPUT = Path("output/login.png")
CONTENT = "label, input, select, textarea, button, a"

OUTPUT.parent.mkdir(exist_ok=True)

""" Drawn smallest rectangle around the visible content of a form"""
def content_box(form: Locator) -> tuple[float, float, float, float] | None:
    boxes = [item.bounding_box() for item in form.locator(CONTENT).all()]
    visible = [box for box in boxes if box is not None]
    if not visible:
        return None
    
    left = min(box['x'] for box in visible)
    top = min(box['y'] for box in visible)
    right = max(box['x'] + box['width']  for box in visible)
    bottom = max(box['y'] + box['height']  for box in visible)
    
    return left, top, right, bottom 


with sync_playwright() as p:
    browser  = p.chromium.launch()
    page = browser.new_page(viewport={"width":1280, "height":720})
    page.goto(PAGE.resolve().as_uri())
    page.screenshot(path=OUTPUT)
    
    boxes = [content_box(form) for form in page.locator('form').all()]
    browser.close()
    
    image = Image.open(OUTPUT)
    draw = ImageDraw.Draw(image)
    
    for box in boxes:
        if box is None:
            continue
        print(box)
        draw.rectangle(box, outline='red', width=3)
        
        image.save(OUTPUT)