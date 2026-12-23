"""
config.py
Shared constants and defaults. Works like a header file: every other
module imports from here so the values live in one place.
"""

# Brightness ramp, dark -> light (same one the reference project uses)
DEFAULT_RAMP = " .-=+*x#$&X@"

# Other ramps we can offer in the GUI later
RAMPS = {
    "simple": " .:-=+*#%@",
    "detailed": " .-=+*x#$&X@",
    "blocks": " ░▒▓█",
    "numbers": " 1234567890",
}

# Defaults for the converter
DEFAULT_COLS = 100
DEFAULT_CHAR_RATIO = 2.0  # characters are about 2x taller than wide

DEFAULT_BRIGHTNESS = 1.0  # 1.0 leaves the image as it is, 1.5 is 50% brighter

# Color settings
COLOR_MODES = ["none", "original", "mono", "gradient"]
DEFAULT_COLOR_MODE = "original"
DEFAULT_MONO_COLOR = (0, 255, 70)  # matrix green
DEFAULT_GRADIENT = [(150, 60, 255), (0, 220, 220)]  # purple -> cyan, dark to light
DEFAULT_BG = (0, 0, 0)  # background color of the PNG

# Wallpaper size shortcuts, any WIDTHxHEIGHT also works
SIZE_PRESETS = {
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "4k": (3840, 2160),
    "phone": (1080, 2400),
}

# PNG renderer settings
DEFAULT_FONT_SIZE = 14
MIN_FONT_SIZE = 4
MAX_FONT_SIZE = 200
MIN_CANVAS_SIDE = 64          # smallest width or height in pixels
MAX_CANVAS_SIDE = 7680        # biggest width or height in pixels
MAX_CANVAS_PIXELS = 7680 * 4320  # 8K, about 100 MB of memory as RGB

# Monospace fonts to try, in order. Pillow looks for these in the system font folders.
FONT_CANDIDATES = [
    "consola.ttf",              # Windows
    "DejaVuSansMono.ttf",       # Linux
    "LiberationMono-Regular.ttf",
    "Menlo.ttc",                # macOS
    "Monaco.ttf",
    "cour.ttf",                 # Courier New on Windows
    "FreeMono.ttf",
]