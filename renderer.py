"""
renderer.py
Draws the colored ASCII cells onto a PNG at whatever size the user wants.
The size decides the grid, not the other way around: we measure one
character of the font, then fit as many columns and rows as the canvas holds.
"""

from PIL import Image, ImageDraw, ImageFont

from config import (DEFAULT_RAMP, DEFAULT_COLOR_MODE, DEFAULT_MONO_COLOR,
                    DEFAULT_GRADIENT, DEFAULT_BG, DEFAULT_FONT_SIZE,
                    MIN_FONT_SIZE, MAX_FONT_SIZE, MIN_CANVAS_SIDE,
                    MAX_CANVAS_SIDE, MAX_CANVAS_PIXELS, FONT_CANDIDATES,
                    SIZE_PRESETS)
from converter import image_to_ascii_cells, brightness


def parse_size(text):
    """'1920x1080' or a preset name like '4k' -> (width, height)."""
    if text.lower() in SIZE_PRESETS:
        return SIZE_PRESETS[text.lower()]
    parts = text.lower().replace(" ", "").split("x")
    try:
        if len(parts) != 2:
            raise ValueError
        return int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"bad size {text!r}, use width x height like 1920x1080, "
                         f"or one of: {', '.join(SIZE_PRESETS)}")


def check_limits(width, height, font_size):
    """Refuse sizes that are too small, or so big they could eat all the memory."""
    if not (MIN_CANVAS_SIDE <= width <= MAX_CANVAS_SIDE
            and MIN_CANVAS_SIDE <= height <= MAX_CANVAS_SIDE):
        raise ValueError(f"width and height must be between {MIN_CANVAS_SIDE} "
                         f"and {MAX_CANVAS_SIDE} pixels")
    if width * height > MAX_CANVAS_PIXELS:
        raise ValueError(f"canvas is too big, the limit is {MAX_CANVAS_PIXELS:,} pixels "
                         f"in total (about 7680x4320)")
    if not (MIN_FONT_SIZE <= font_size <= MAX_FONT_SIZE):
        raise ValueError(f"font size must be between {MIN_FONT_SIZE} and {MAX_FONT_SIZE}")


def load_font(size, font_path=None):
    """Use the font file the user gave, or the first monospace font we can find."""
    if font_path:
        try:
            return ImageFont.truetype(font_path, size)
        except OSError:
            raise ValueError(f"could not open the font file {font_path!r}")
    for name in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)  # last resort, not monospace but still works


def cell_size(font):
    """Width and height in pixels of one character cell."""
    ascent, descent = font.getmetrics()
    return max(1, round(font.getlength("M"))), max(1, ascent + descent)


def crop_to_aspect(img, target_ratio):
    """Trim the edges of the image (centered) until width / height == target_ratio."""
    w, h = img.size
    if w / h > target_ratio:  # too wide, trim the sides
        new_w = max(1, round(h * target_ratio))
        left = (w - new_w) // 2
        return img.crop((left, 0, left + new_w, h))
    new_h = max(1, round(w / target_ratio))  # too tall, trim top and bottom
    top = (h - new_h) // 2
    return img.crop((0, top, w, top + new_h))


def render_wallpaper(img, width, height, ramp=DEFAULT_RAMP, invert=False,
                     color_mode=DEFAULT_COLOR_MODE, mono=DEFAULT_MONO_COLOR,
                     gradient=DEFAULT_GRADIENT, bg=DEFAULT_BG,
                     font_size=DEFAULT_FONT_SIZE, font_path=None, fit=False):
    """
    Turn an image into a width x height PNG made of colored characters.
    Returns a PIL image, call save_png() to write it to disk.

    fit=False: fill the whole canvas, trimming the edges of the image if needed
    fit=True : keep the whole image, leave background color around it
    """
    check_limits(width, height, font_size)
    font = load_font(font_size, font_path)
    cw, ch = cell_size(font)
    cols, rows = width // cw, height // ch
    if cols < 1 or rows < 1:
        raise ValueError("the font is too big for this canvas")

    # a character is not square, so tell the converter how tall this font really is
    char_ratio = ch / cw

    if fit:
        # shrink the grid until the whole image fits inside the canvas
        w, h = img.size
        cols = max(1, min(cols, int(rows * ch * w / (cw * h))))
        # work out the matching height, without going past the canvas
        rows = max(1, min(rows, int(round(h / w * cols / char_ratio))))
    else:
        img = crop_to_aspect(img, (cols * cw) / (rows * ch))

    if color_mode == "none":  # plain look: white on dark backgrounds, black on light ones
        color_mode = "mono"
        mono = (255, 255, 255) if brightness(*bg) < 128 else (0, 0, 0)

    cells = image_to_ascii_cells(img, cols, char_ratio, ramp, invert,
                                 color_mode, mono, gradient, rows)

    canvas = Image.new("RGB", (width, height), bg)
    # center the grid, the leftover pixels become an even margin
    ox = (width - len(cells[0]) * cw) // 2
    oy = (height - len(cells) * ch) // 2

    masks = {}  # one cached shape per character, so each glyph is only drawn once
    for y, row in enumerate(cells):
        for x, (c, color) in enumerate(row):
            if c == " ":
                continue
            mask = masks.get(c)
            if mask is None:
                mask = Image.new("L", (cw, ch), 0)
                ImageDraw.Draw(mask).text((0, 0), c, font=font, fill=255)
                masks[c] = mask
            canvas.paste(color, (ox + x * cw, oy + y * ch), mask)
    return canvas


def save_png(canvas, path):
    """Save the image as a PNG. Adds .png to the name if it is missing."""
    if not path.lower().endswith(".png"):
        path += ".png"
    canvas.save(path, "PNG")
    return path