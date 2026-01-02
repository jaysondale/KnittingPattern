"""Grid generation for knitting patterns."""

import numpy as np
from PIL import Image
from typing import Tuple, List
from .color_matcher import ColorMatcher
from .image_processor import ImageProcessor


class GridGenerator:
    """Generates stitch grids with borders, backgrounds, and images."""

    def __init__(self, width: int, height: int):
        """
        Initialize grid generator.

        Args:
            width: Width of the grid in stitches
            height: Height of the grid in stitches
        """
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive")

        self.width = width
        self.height = height
        self.color_matcher = ColorMatcher()
        self.image_processor = ImageProcessor()

    def create_grid(
        self,
        border_width: int,
        border_color: Tuple[int, int, int],
        background_color: Tuple[int, int, int],
        image: Image.Image = None,
        image_palette: List[Tuple[int, int, int]] = None,
        image_size: str = 'medium'
    ) -> np.ndarray:
        """
        Create the complete stitch grid.

        Args:
            border_width: Width of border in stitches on each side
            border_color: RGB tuple for border color
            background_color: RGB tuple for background color
            image: Optional PIL Image to place in center
            image_palette: List of RGB colors extracted from the image
            image_size: Size category for the image ('small', 'medium', 'large')

        Returns:
            Numpy array of shape (height, width, 3) with RGB values
        """
        # Validate border width
        if border_width < 0:
            raise ValueError("Border width cannot be negative")
        if border_width * 2 >= self.width or border_width * 2 >= self.height:
            raise ValueError(
                f"Border width ({border_width}) is too large for grid size "
                f"({self.width} x {self.height})"
            )

        # 1. Initialize grid with background color
        grid = np.full((self.height, self.width, 3), background_color, dtype=np.uint8)

        # 2. Apply border
        if border_width > 0:
            grid = self._apply_border(grid, border_width, border_color)

        # 3. Place and quantize image in center (if provided)
        if image is not None and image_palette is not None:
            grid = self._place_image(
                grid,
                image,
                image_palette,
                border_width,
                image_size,
                background_color
            )

        return grid

    def _apply_border(
        self,
        grid: np.ndarray,
        border_width: int,
        border_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """
        Apply border around grid edges.

        Args:
            grid: Numpy array representing the grid
            border_width: Width of border in stitches
            border_color: RGB tuple for border

        Returns:
            Grid with border applied
        """
        # Top border
        grid[:border_width, :] = border_color

        # Bottom border
        grid[-border_width:, :] = border_color

        # Left border
        grid[:, :border_width] = border_color

        # Right border
        grid[:, -border_width:] = border_color

        return grid

    def _place_image(
        self,
        grid: np.ndarray,
        image: Image.Image,
        palette: List[Tuple[int, int, int]],
        border_width: int,
        image_size: str,
        background_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """
        Resize image to fit, quantize to palette, and place in center.

        Args:
            grid: Numpy array representing the grid
            image: PIL Image to place
            palette: List of RGB colors to quantize image to
            border_width: Width of border (to calculate available space)
            image_size: Size category ('small', 'medium', 'large')
            background_color: RGB tuple for background (used for transparent pixels)

        Returns:
            Grid with image placed in center
        """
        # Calculate target dimensions for the image
        image_width, image_height = self.image_processor.calculate_image_dimensions(
            self.width,
            self.height,
            border_width,
            image_size
        )

        # Resize image to match stitch count
        resized_image = self.image_processor.resize_image(
            image,
            image_width,
            image_height,
            maintain_aspect_ratio=True
        )

        # Convert resized image to numpy array
        image_array = np.array(resized_image)

        # Quantize image to palette using nearest color matching
        # Handle transparency by using background color for transparent pixels
        quantized_image = self._quantize_to_palette(image_array, palette, background_color)

        # Calculate position to center the image
        available_width = self.width - (2 * border_width)
        available_height = self.height - (2 * border_width)

        x_offset = border_width + (available_width - image_width) // 2
        y_offset = border_width + (available_height - image_height) // 2

        # Place quantized image in grid
        grid[
            y_offset:y_offset + image_height,
            x_offset:x_offset + image_width
        ] = quantized_image

        return grid

    def _quantize_to_palette(
        self,
        image_array: np.ndarray,
        palette: List[Tuple[int, int, int]],
        background_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """
        Quantize image colors to the nearest colors in palette.
        Handles transparency by replacing transparent pixels with background color.

        Args:
            image_array: Numpy array of shape (height, width, 3) or (height, width, 4)
            palette: List of RGB tuples to quantize to
            background_color: RGB tuple to use for transparent pixels

        Returns:
            Quantized image array of shape (height, width, 3)
        """
        # Get image dimensions
        height, width, channels = image_array.shape

        # Check if image has alpha channel (RGBA)
        if channels == 4:
            # Extract RGB and alpha channels
            rgb_array = image_array[:, :, :3]
            alpha_array = image_array[:, :, 3]

            # Flatten RGB to list of pixels
            pixels = rgb_array.reshape(-1, 3).astype(np.float32)

            # Use vectorized nearest color matching
            quantized_pixels = self.color_matcher.find_nearest_colors_vectorized(
                pixels,
                palette
            )

            # Reshape back to image dimensions
            quantized_image = quantized_pixels.reshape(height, width, 3)

            # Replace pixels with low alpha (transparent) with background color
            # Create a mask for transparent pixels (alpha < 128)
            transparent_mask = alpha_array < 128

            # Apply background color to transparent pixels
            quantized_image[transparent_mask] = background_color

            return quantized_image
        else:
            # RGB image without transparency
            # Flatten image to list of pixels
            pixels = image_array.reshape(-1, 3).astype(np.float32)

            # Use vectorized nearest color matching
            quantized_pixels = self.color_matcher.find_nearest_colors_vectorized(
                pixels,
                palette
            )

            # Reshape back to image dimensions
            quantized_image = quantized_pixels.reshape(height, width, 3)

            return quantized_image
