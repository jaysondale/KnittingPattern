"""Color extraction using K-means clustering."""

import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
from typing import List, Tuple


class ColorExtractor:
    """Extracts dominant colors from images using K-means clustering."""

    def __init__(self, num_colors: int):
        """
        Initialize color extractor.

        Args:
            num_colors: Number of colors to extract from the image
        """
        if num_colors <= 0:
            raise ValueError("num_colors must be positive")
        self.num_colors = num_colors

    def extract_colors(self, image: Image.Image) -> List[Tuple[int, int, int]]:
        """
        Extract N dominant colors from image using K-means clustering.
        For images with transparency, only extracts colors from non-transparent pixels.

        Args:
            image: PIL Image object (RGB or RGBA)

        Returns:
            List of RGB tuples representing the dominant colors,
            sorted by frequency (most common first)
        """
        # Convert image to numpy array
        image_array = np.array(image)

        # Handle RGBA images - only extract from non-transparent pixels
        if image.mode == 'RGBA':
            # Extract RGB and alpha channels
            rgb_array = image_array[:, :, :3]
            alpha_array = image_array[:, :, 3]

            # Create mask for non-transparent pixels (alpha >= 128)
            non_transparent_mask = alpha_array >= 128

            # Get only non-transparent pixels
            # Reshape to 2D: (height, width, 3) -> (height*width, 3)
            rgb_flat = rgb_array.reshape(-1, 3)
            alpha_flat = alpha_array.reshape(-1)

            # Filter to only non-transparent pixels
            pixels = rgb_flat[alpha_flat >= 128]
        else:
            # RGB image - use all pixels
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
                image_array = np.array(image)

            # Convert image to numpy array and flatten to list of pixels
            # Shape: (height, width, 3) -> (num_pixels, 3)
            pixels = image_array.reshape(-1, 3)

        # Handle case where image has fewer unique colors than requested
        unique_colors = np.unique(pixels, axis=0)
        if len(unique_colors) <= self.num_colors:
            # If image has fewer colors than requested, just return unique colors
            return [tuple(color) for color in unique_colors]

        # Apply K-means clustering
        # n_init=10 for better convergence
        kmeans = KMeans(
            n_clusters=self.num_colors,
            random_state=42,
            n_init=10
        )
        kmeans.fit(pixels)

        # Get cluster centers (dominant colors) and round to integers
        colors = kmeans.cluster_centers_.astype(int)

        # Get cluster labels for each pixel to sort by frequency
        labels = kmeans.labels_
        label_counts = np.bincount(labels)

        # Sort colors by frequency (most common first)
        sorted_indices = np.argsort(-label_counts)
        sorted_colors = colors[sorted_indices]

        # Convert to list of tuples
        return [tuple(color) for color in sorted_colors]

    def extract_colors_simple(self, image: Image.Image) -> List[Tuple[int, int, int]]:
        """
        Extract colors using PIL's built-in quantization (faster but less control).

        Args:
            image: PIL Image object

        Returns:
            List of RGB tuples representing the dominant colors
        """
        # Convert to RGB if not already
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Use PIL's quantize method
        quantized = image.quantize(colors=self.num_colors)

        # Convert back to RGB to get palette
        quantized_rgb = quantized.convert('RGB')

        # Extract unique colors
        pixels = np.array(quantized_rgb).reshape(-1, 3)
        unique_colors = np.unique(pixels, axis=0)

        return [tuple(color) for color in unique_colors[:self.num_colors]]
