# Knitting Pattern Generator

A CLI tool to generate knitting patterns from images. Create beautiful knitted blanket patterns with customizable borders, backgrounds, and color palettes.

## Features

- Generate rectangular knitting patterns for blankets
- Add customizable borders with different colors
- Set background colors
- Superimpose images onto patterns with automatic color extraction
- Configurable image sizes (small, medium, large)
- Automatic color quantization using K-means clustering
- Export as PNG with visible stitch grid

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Command Structure

```bash
python -m knitting_pattern pattern \
  --width <stitches> \
  --height <stitches> \
  --image <filepath> \
  --border-top-bottom <rows> \
  --border-left-right <stitches> \
  --background-color <color> \
  --border-color <color> \
  --image-size <small|medium|large> \
  --num-colors <number> \
  --output <output.png>
```

### Examples

#### Example 1: Superhero Blanket Pattern

Create a 100x100 stitch pattern with a 12-stitch navy border and a superhero image in the center:

```bash
python -m knitting_pattern pattern \
  --width 100 \
  --height 100 \
  --image superhero.png \
  --border-top-bottom 12 \
  --border-left-right 12 \
  --background-color "light grey" \
  --border-color navy \
  --image-size large \
  --num-colors 8 \
  --output superhero_blanket.png
```

#### Example 2: Small Logo Pattern

Create a smaller 60x60 pattern with a small centered logo:

```bash
python -m knitting_pattern pattern \
  --width 60 \
  --height 60 \
  --image logo.png \
  --border-top-bottom 5 \
  --border-left-right 5 \
  --background-color white \
  --border-color black \
  --image-size small \
  --num-colors 5 \
  --output logo_pattern.png
```

#### Example 3: Rectangular Border Blanket

Create a rectangular 120x80 pattern with different border sizes (22 rows top/bottom, 12 stitches left/right):

```bash
python -m knitting_pattern pattern \
  --width 120 \
  --height 80 \
  --image landscape.jpg \
  --border-top-bottom 22 \
  --border-left-right 12 \
  --background-color "sky blue" \
  --border-color "dark green" \
  --image-size medium \
  --num-colors 10 \
  --output landscape_blanket.png
```

## Parameters

### Required Parameters

- `--width`: Width of the pattern in stitches (must be positive)
- `--height`: Height of the pattern in stitches (must be positive)
- `--image`: Path to the image file to use in the pattern
- `--border-top-bottom`: Width of the border on top and bottom in rows/stitches
- `--border-left-right`: Width of the border on left and right in stitches
  - These can be different to create rectangular borders (e.g., 22 rows on top/bottom, 12 stitches on left/right)
- `--background-color`: Color name for the background area
- `--border-color`: Color name for the border
- `--image-size`: Size of the image (`small`, `medium`, or `large`)
  - `small`: 40% of available space
  - `medium`: 60% of available space
  - `large`: 80% of available space
- `--num-colors`: Number of colors to extract from the image

### Optional Parameters

- `--output`: Output file path (default: `pattern.png`)
- `--stitch-size`: Size of each stitch in pixels in the output (default: 20)

## Available Colors

The following color names are available for borders and backgrounds:

- `blue`, `light blue`, `sky blue`, `navy`
- `grey`/`gray`, `light grey`, `dark grey`
- `white`, `black`
- `red`, `dark red`
- `green`, `light green`, `dark green`
- `yellow`, `orange`
- `purple`, `pink`, `magenta`
- `brown`, `beige`, `cream`, `tan`
- `maroon`, `teal`, `cyan`

## How It Works

1. **Color Extraction**: The tool uses K-means clustering to extract the specified number of dominant colors from your input image
2. **Image Resizing**: The image is resized to fit the specified size while maintaining aspect ratio
3. **Color Quantization**: Each pixel in the resized image is mapped to the nearest color in the extracted palette
4. **Grid Generation**: A stitch grid is created with the border, background, and quantized image
5. **Rendering**: The grid is rendered to a PNG file with visible grid lines around each stitch

## Output

The tool generates a PNG file where:
- Each square represents one stitch in your knitting pattern
- Each stitch is 20x20 pixels by default (configurable with `--stitch-size`)
- Black grid lines separate individual stitches for easy counting
- Colors are automatically extracted from your image and mapped to the pattern

## Tips

- **Border Size**: Make sure your border width is less than half the grid dimensions
- **Number of Colors**: Start with 5-10 colors for simpler patterns. More colors = more complex knitting
- **Image Size**:
  - Use `large` to make the image the focal point
  - Use `small` for subtle accent images
  - Use `medium` for balanced designs
- **Stitch Count**: Consider your actual knitting project size. A typical blanket might be 100-200 stitches wide

## Requirements

- Python 3.9+
- Pillow (PIL) - Image processing
- Click - CLI framework
- scikit-learn - K-means clustering
- numpy - Array operations

## Project Structure

```
KnittingPattern/
├── requirements.txt
├── README.md
├── src/
│   └── knitting_pattern/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py               # CLI interface
│       ├── color_extractor.py   # Color extraction
│       ├── color_matcher.py     # Color matching
│       ├── grid_generator.py    # Grid generation
│       ├── pattern_renderer.py  # PNG rendering
│       ├── image_processor.py   # Image processing
│       └── constants.py         # Color definitions
└── tests/
    └── fixtures/
```

## License

This project is provided as-is for personal and educational use.
