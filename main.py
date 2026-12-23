"""
main.py
Command line entry point.

Usage:
    python main.py <image> [-w WIDTH] [-cr RATIO] [--invert] [-o out.txt]
                   [--charset NAME] [--brightness N]
                   [--color none|original|mono|gradient]
                   [--mono-color HEX] [--gradient HEX HEX ...]
                   [--png out.png] [--size WIDTHxHEIGHT|PRESET] [--bg HEX]
                   [--font-size N] [--font PATH] [--fit]

Needs: pip install pillow
"""

import argparse
import os
import sys

from PIL import ImageEnhance

from config import (DEFAULT_RAMP, DEFAULT_COLS, DEFAULT_CHAR_RATIO,
                    COLOR_MODES, DEFAULT_COLOR_MODE, DEFAULT_MONO_COLOR,
                    DEFAULT_GRADIENT, DEFAULT_FONT_SIZE, RAMPS,
                    SIZE_PRESETS, DEFAULT_BRIGHTNESS)
from image_io import load_image
from converter import image_to_ascii, image_to_ascii_cells
from colorizer import hex_to_rgb, cells_to_ansi
from renderer import parse_size, render_wallpaper, save_png


def main():
    # This Parser is used for command line arguments, and the help text is shown when you run `python main.py -h`.
    p = argparse.ArgumentParser(description="Convert an image to plain ASCII art.")
    p.add_argument("image", help="path to the image")
    p.add_argument("-w", "--width", type=int,
                   help=f"width in characters (default {DEFAULT_COLS})")
    p.add_argument("-cr", "--char-ratio", type=float,
                   help=f"character height to width ratio (default {DEFAULT_CHAR_RATIO})")
    p.add_argument("--ramp", help="your own characters, from darkest to lightest")
    p.add_argument("--charset", choices=RAMPS, help="a ready-made character set")
    p.add_argument("--brightness", type=float, default=DEFAULT_BRIGHTNESS,
                   help="1.0 is unchanged, 1.5 is brighter, 0.7 is darker")
    p.add_argument("--invert", action="store_true", help="flip the brightness mapping")
    p.add_argument("-o", "--output", help="save to a .txt file instead of printing (plain, no color)")
    p.add_argument("--color", choices=COLOR_MODES, default=DEFAULT_COLOR_MODE,
                   help=f"color mode (default {DEFAULT_COLOR_MODE})")
    p.add_argument("--mono-color", metavar="HEX", help="color for mono mode, like 00ff46")
    p.add_argument("--gradient", nargs="+", metavar="HEX",
                   help="2 or more colors for gradient mode, dark to light")
    p.add_argument("--png", metavar="FILE", help="save a wallpaper PNG instead of printing")
    p.add_argument("--size", default="1920x1080", metavar="SIZE",
                   help=f"WIDTHxHEIGHT or {', '.join(SIZE_PRESETS)}, used with --png (default 1920x1080)")
    p.add_argument("--bg", default="000000", metavar="HEX",
                   help="wallpaper background color (default 000000, use --invert on light colors)")
    p.add_argument("--font-size", type=int, default=DEFAULT_FONT_SIZE,
                   help=f"character size in pixels, smaller means more detail (default {DEFAULT_FONT_SIZE})")
    p.add_argument("--font", metavar="PATH", help="path to a monospace .ttf font file")
    p.add_argument("--fit", action="store_true",
                   help="keep the whole image instead of filling the canvas and trimming the edges")
    args = p.parse_args()

    # Check the values before doing any work
    if args.ramp is not None and args.charset:
        p.error("use --ramp or --charset, not both")
    if args.ramp == "":
        p.error("--ramp needs at least one character")
    if args.width is not None and args.width < 1:
        p.error("--width must be at least 1")
    if args.char_ratio is not None and args.char_ratio <= 0:
        p.error("--char-ratio must be more than 0")
    if args.brightness < 0:
        p.error("--brightness cannot be negative")
    if args.png:
        ignored = [name for name, value in (("--width", args.width),
                                            ("--char-ratio", args.char_ratio),
                                            ("--output", args.output)) if value is not None]
        if ignored:
            print(f"Note: {', '.join(ignored)} not used with --png "
                  "(use --font-size to change the detail)", file=sys.stderr)

    ramp = args.ramp if args.ramp is not None else RAMPS.get(args.charset, DEFAULT_RAMP)
    cols = args.width if args.width is not None else DEFAULT_COLS
    char_ratio = args.char_ratio if args.char_ratio is not None else DEFAULT_CHAR_RATIO

    # This Try/Except block attempts to parse the color arguments provided by the user. If the colors are not valid hex values, it will print an error message and exit.
    try:
        mono = hex_to_rgb(args.mono_color) if args.mono_color else DEFAULT_MONO_COLOR
        gradient = [hex_to_rgb(c) for c in args.gradient] if args.gradient else DEFAULT_GRADIENT
    except ValueError as e:
        sys.exit(str(e))

    # This Try/Except block attempts to load the image specified by the user. If it fails, it prints an error message and exits.
    try:
        img = load_image(args.image)
    except Exception as e:
        sys.exit(f"Could not open image: {e}")

    if args.brightness != 1.0:
        img = ImageEnhance.Brightness(img).enhance(args.brightness)

    # this is the wallpaper mode, render a PNG instead of printing to console
    if args.png: 
        try:
            width, height = parse_size(args.size)
            canvas = render_wallpaper(img, width, height, ramp, args.invert,
                                      args.color, mono, gradient, hex_to_rgb(args.bg),
                                      args.font_size, args.font, args.fit)
            out = save_png(canvas, args.png)
        except (ValueError, OSError) as e:
            sys.exit(f"Could not render: {e}")
        print(f"Saved {width}x{height} wallpaper to {out}")
    elif args.output or args.color == "none":
        lines = image_to_ascii(img, cols, char_ratio, ramp, args.invert)
        text = "\n".join(lines)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text + "\n")
            print(f"Saved {len(lines)} rows x {cols} cols to {args.output}")
        else:
            print(text)
    else:
        if os.name == "nt":
            os.system("")  # turns on ANSI colors in the Windows console
        cells = image_to_ascii_cells(img, cols, char_ratio, ramp,
                                     args.invert, args.color, mono, gradient)
        print(cells_to_ansi(cells))


if __name__ == "__main__":
    main()