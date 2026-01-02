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
        border_top_bottom: int,
        border_left_right: int,
        border_color: Tuple[int, int, int],
        background_color: Tuple[int, int, int],
        image: Image.Image = None,
        image_palette: List[Tuple[int, int, int]] = None,
        image_size: str = 'medium'
    ) -> np.ndarray:
        """
        Create the complete stitch grid.

        Args:
            border_top_bottom: Width of border on top and bottom in rows/stitches
            border_left_right: Width of border on left and right in stitches
            border_color: RGB tuple for border color
            background_color: RGB tuple for background color
            image: Optional PIL Image to place in center
            image_palette: List of RGB colors extracted from the image
            image_size: Size category for the image ('small', 'medium', 'large')

        Returns:
            Numpy array of shape (height, width, 3) with RGB values
        """
        # Validate border widths
        if border_top_bottom < 0:
            raise ValueError("Border top/bottom cannot be negative")
        if border_left_right < 0:
            raise ValueError("Border left/right cannot be negative")
        if border_left_right * 2 >= self.width:
            raise ValueError(
                f"Border left/right ({border_left_right}) is too large for grid width "
                f"({self.width})"
            )
        if border_top_bottom * 2 >= self.height:
            raise ValueError(
                f"Border top/bottom ({border_top_bottom}) is too large for grid height "
                f"({self.height})"
            )

        # 1. Initialize grid with background color
        grid = np.full((self.height, self.width, 3), background_color, dtype=np.uint8)

        # 2. Apply border
        if border_top_bottom > 0 or border_left_right > 0:
            grid = self._apply_border(grid, border_top_bottom, border_left_right, border_color)

        # 3. Place and quantize image in center (if provided)
        if image is not None and image_palette is not None:
            grid = self._place_image(
                grid,
                image,
                image_palette,
                border_top_bottom,
                border_left_right,
                image_size,
                background_color
            )

        return grid

    def _apply_border(
        self,
        grid: np.ndarray,
        border_top_bottom: int,
        border_left_right: int,
        border_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """
        Apply border around grid edges with different widths for horizontal and vertical.

        Args:
            grid: Numpy array representing the grid
            border_top_bottom: Width of border on top and bottom in rows
            border_left_right: Width of border on left and right in stitches
            border_color: RGB tuple for border

        Returns:
            Grid with border applied
        """
        # Top border
        if border_top_bottom > 0:
            grid[:border_top_bottom, :] = border_color

        # Bottom border
        if border_top_bottom > 0:
            grid[-border_top_bottom:, :] = border_color

        # Left border
        if border_left_right > 0:
            grid[:, :border_left_right] = border_color

        # Right border
        if border_left_right > 0:
            grid[:, -border_left_right:] = border_color

        return grid

    def _place_image(
        self,
        grid: np.ndarray,
        image: Image.Image,
        palette: List[Tuple[int, int, int]],
        border_top_bottom: int,
        border_left_right: int,
        image_size: str,
        background_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """
        Resize image to fit, quantize to palette, and place in center.

        Args:
            grid: Numpy array representing the grid
            image: PIL Image to place
            palette: List of RGB colors to quantize image to
            border_top_bottom: Width of border on top and bottom
            border_left_right: Width of border on left and right
            image_size: Size category ('small', 'medium', 'large')
            background_color: RGB tuple for background (used for transparent pixels)

        Returns:
            Grid with image placed in center
        """
        # Calculate target dimensions for the image
        image_width, image_height = self.image_processor.calculate_image_dimensions(
            self.width,
            self.height,
            border_top_bottom,
            border_left_right,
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
        available_width = self.width - (2 * border_left_right)
        available_height = self.height - (2 * border_top_bottom)

        x_offset = border_left_right + (available_width - image_width) // 2
        y_offset = border_top_bottom + (available_height - image_height) // 2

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
