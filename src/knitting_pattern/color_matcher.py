"""Color matching utilities for knitting patterns."""

import numpy as np
from typing import Tuple, List
from .constants import COLOR_PALETTE


class ColorMatcher:
    """Handles color name resolution and nearest color matching."""

    def __init__(self):
        self.color_palette = COLOR_PALETTE

    def get_color_rgb(self, color_name: str) -> Tuple[int, int, int]:
        """
        Convert color name to RGB tuple.

        Args:
            color_name: Name of the color (e.g., 'blue', 'light grey')

        Returns:
            RGB tuple (R, G, B) where each value is 0-255

        Raises:
            ValueError: If color name is not found in palette
        """
        color_lower = color_name.lower().strip()
        if color_lower not in self.color_palette:
            available_colors = ', '.join(sorted(self.color_palette.keys()))
            raise ValueError(
                f"Color '{color_name}' not found in palette. "
                f"Available colors: {available_colors}"
            )
        return self.color_palette[color_lower]

    def find_nearest_color(
        self,
        rgb: Tuple[int, int, int],
        palette: List[Tuple[int, int, int]]
    ) -> Tuple[int, int, int]:
        """
        Find nearest color in palette using Euclidean distance in RGB space.

        Args:
            rgb: Target RGB color as (R, G, B) tuple
            palette: List of available RGB colors

        Returns:
            Nearest RGB color from palette
        """
        if not palette:
            raise ValueError("Palette cannot be empty")

        # Convert to numpy arrays for efficient calculation
        rgb_array = np.array(rgb, dtype=np.float32)
        palette_array = np.array(palette, dtype=np.float32)

        # Calculate Euclidean distances: sqrt((R1-R2)² + (G1-G2)² + (B1-B2)²)
        distances = np.sqrt(np.sum((palette_array - rgb_array) ** 2, axis=1))

        # Find index of minimum distance
        nearest_idx = np.argmin(distances)

        return palette[nearest_idx]

    def find_nearest_colors_vectorized(
        self,
        rgb_array: np.ndarray,
        palette: List[Tuple[int, int, int]]
    ) -> np.ndarray:
        """
        Find nearest colors for multiple RGB values at once (vectorized).

        Args:
            rgb_array: Numpy array of shape (n, 3) with RGB values
            palette: List of available RGB colors

        Returns:
            Numpy array of shape (n, 3) with nearest colors from palette
        """
        if not palette:
            raise ValueError("Palette cannot be empty")

        palette_array = np.array(palette, dtype=np.float32)

        # Calculate distances for all pixels at once
        # Shape: (n_pixels, n_palette_colors)
        distances = np.sqrt(
            np.sum(
                (rgb_array[:, np.newaxis, :] - palette_array[np.newaxis, :, :]) ** 2,
                axis=2
            )
        )

        # Find nearest color for each pixel
        nearest_indices = np.argmin(distances, axis=1)

        return palette_array[nearest_indices].astype(np.uint8)
