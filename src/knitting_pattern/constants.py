"""Constants for the knitting pattern generator."""

# Color palette for border/background
COLOR_PALETTE = {
    'blue': (0, 0, 255),
    'light blue': (173, 216, 230),
    'sky blue': (135, 206, 235),
    'navy': (0, 0, 128),
    'grey': (128, 128, 128),
    'gray': (128, 128, 128),  # Alias for grey
    'light grey': (211, 211, 211),
    'light gray': (211, 211, 211),  # Alias
    'dark grey': (169, 169, 169),
    'dark gray': (169, 169, 169),  # Alias
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'red': (255, 0, 0),
    'dark red': (139, 0, 0),
    'green': (0, 128, 0),
    'light green': (144, 238, 144),
    'dark green': (0, 100, 0),
    'yellow': (255, 255, 0),
    'orange': (255, 165, 0),
    'purple': (128, 0, 128),
    'pink': (255, 192, 203),
    'brown': (165, 42, 42),
    'beige': (245, 245, 220),
    'cream': (255, 253, 208),
    'tan': (210, 180, 140),
    'maroon': (128, 0, 0),
    'teal': (0, 128, 128),
    'cyan': (0, 255, 255),
    'magenta': (255, 0, 255),
}

# Image size ratios
IMAGE_SIZE_RATIOS = {
    'small': 0.4,
    'medium': 0.6,
    'large': 0.8,
}

# Rendering defaults
DEFAULT_STITCH_SIZE = 20  # pixels per stitch
DEFAULT_GRID_LINE_WIDTH = 1
