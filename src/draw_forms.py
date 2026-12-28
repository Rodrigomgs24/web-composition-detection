from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import Locator, sync_playwright

PAGE = Path("examples/login.html")
OUTPUT = Path("output/login.png")
NO_TITLES = Path("output/login_no_titles.png")

CONTENT = "label, input, select, textarea, button, a"
HEADINGS = "h1, h2, h3, h4, h5, h6"
HIDE_TITLES = HEADINGS + " { -webkit-text-fill-color:transparent !important; }"
MAX_GAP = 50

# left, top, right, bottom
Box = tuple[float, float, float, float]

OUTPUT.parent.mkdir(exist_ok=True)

def content_box(form: Locator) -> Box | None:
    """ Drawn smallest rectangle around the visible content of a form"""

    boxes = [item.bounding_box() for item in form.locator(CONTENT).all()]
    visible = [box for box in boxes if box is not None]
    if not visible: return None
    
    left = min(box['x'] for box in visible)
    top = min(box['y'] for box in visible)
    right = max(box['x'] + box['width']  for box in visible)
    bottom = max(box['y'] + box['height']  for box in visible)
    
    return left, top, right, bottom 


def to_corners(item:Locator) -> Box | None:
    """ Corners of a single element"""
    box = item.bounding_box()
    if box is None: return None
    
    return box['x'], box['y'], box['x'] + box['width'], box['y'] + box['height']


def find_title(form:Box, headings: list[Box], forms:list[Box]) -> Box | None:
    """ Closest heading above the form, with no other form in between """
    best: Box | None = None
    for heading in headings:
        gap  = form[1] - heading[3]
        if gap < 0 or gap > MAX_GAP: continue
        blocked = any(
            other[1] >= heading[3] and other[3] <= form[1] for other in forms
        )
        if blocked: continue
        if best is None or heading[3] > best[3]:
            best = heading

    return best
    
    
def join(boxes: list[Box]) -> Box:
    """ Smallest rectangle around all the boxes"""
    left = min(box[0] for box in boxes)
    top = min(box[1] for box in boxes)
    right = max(box[2] for box in boxes)
    bottom = max(box[3] for box in boxes)
    
    return left, top, right, bottom


def text_box(image: Image.Image, no_titles: Image.Image, box: Box) -> Box | None:
    """ Shrink a title box to its text: the pixels that change when it is hidden"""
    left, top, right, bottom = (round(side) for side in box)
    corners = (left, top, right, bottom)
    text = ImageChops.difference(image.crop(corners), no_titles.crop(corners)).getbbox()
    if text is None: return None
    return left + text[0], top + text[1], left + text[2], top + text[3]

with sync_playwright() as p:
    browser  = p.chromium.launch()
    page = browser.new_page(viewport={"width":1280, "height":720})
    page.goto(PAGE.resolve().as_uri())
    page.screenshot(path=OUTPUT)
    page.screenshot(path=NO_TITLES, style=HIDE_TITLES)
    
    form_boxes = [content_box(form) for form in page.locator('form').all()]
    heading_boxes = [to_corners(heading) for heading in page.locator(HEADINGS).all()]
    browser.close()
    
    image = Image.open(OUTPUT).convert("RGB")
    image_no_titles = Image.open(NO_TITLES).convert("RGB")
    
    forms = [box for box in form_boxes if box is not None]
    text_boxes = [text_box(image, image_no_titles, box) for box in heading_boxes if box is not None]
    headings = [box for box  in text_boxes if box is not None]

    draw = ImageDraw.Draw(image)
    
    for form in forms:
        title = find_title(form, headings,forms)
        box = form if title is None else join([form, title])
        print(box)
        draw.rectangle(box, outline='red', width=3)
    image.save(OUTPUT)