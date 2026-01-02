"""Image loading and processing utilities."""

from PIL import Image
from typing import Tuple
from .constants import IMAGE_SIZE_RATIOS


class ImageProcessor:
    """Handles image loading, resizing, and dimension calculations."""

    SIZE_RATIOS = IMAGE_SIZE_RATIOS

    def load_image(self, filepath: str) -> Image.Image:
        """
        Load image from file, preserving transparency if present.

        Args:
            filepath: Path to the image file

        Returns:
            PIL Image object in RGB or RGBA mode

        Raises:
            FileNotFoundError: If image file doesn't exist
            Exception: If image cannot be loaded
        """
        try:
            image = Image.open(filepath)
            # Preserve RGBA if image has transparency, otherwise convert to RGB
            if image.mode in ('RGBA', 'LA') or (image.mode == 'P' and 'transparency' in image.info):
                return image.convert('RGBA')
            else:
                return image.convert('RGB')
        except FileNotFoundError:
            raise FileNotFoundError(f"Image file not found: {filepath}")
        except Exception as e:
            raise Exception(f"Failed to load image: {e}")

    def calculate_image_dimensions(
        self,
        grid_width: int,
        grid_height: int,
        border_top_bottom: int,
        border_left_right: int,
        size: str
    ) -> Tuple[int, int]:
        """
        Calculate how many stitches the image should occupy.

        The image is sized to occupy a percentage of the available space
        (after accounting for borders) based on the size parameter.

        Args:
            grid_width: Total width of the grid in stitches
            grid_height: Total height of the grid in stitches
            border_top_bottom: Width of border on top and bottom
            border_left_right: Width of border on left and right
            size: Size category ('small', 'medium', or 'large')

        Returns:
            Tuple of (image_width, image_height) in stitches
        """
        # Calculate available space (excluding borders on all sides)
        available_width = grid_width - (2 * border_left_right)
        available_height = grid_height - (2 * border_top_bottom)

        if available_width <= 0 or available_height <= 0:
            raise ValueError(
                f"Border dimensions (top/bottom: {border_top_bottom}, left/right: {border_left_right}) "
                f"are too large for grid size ({grid_width} x {grid_height})"
            )

        # Apply size ratio
        ratio = self.SIZE_RATIOS[size]
        image_width = int(available_width * ratio)
        image_height = int(available_height * ratio)

        # Ensure at least 1 stitch
        image_width = max(1, image_width)
        image_height = max(1, image_height)

        return image_width, image_height

    def resize_image(
        self,
        image: Image.Image,
        target_width: int,
        target_height: int,
        maintain_aspect_ratio: bool = True
    ) -> Image.Image:
        """
        Resize image to target dimensions.

        Args:
            image: PIL Image to resize
            target_width: Target width in pixels (or stitches)
            target_height: Target height in pixels (or stitches)
            maintain_aspect_ratio: If True, maintain aspect ratio and center

        Returns:
            Resized PIL Image
        """
        if maintain_aspect_ratio:
            return self._resize_with_aspect_ratio(image, target_width, target_height)
        else:
            # Stretch to fill
            return image.resize(
                (target_width, target_height),
                Image.Resampling.LANCZOS
            )

    def _resize_with_aspect_ratio(
        self,
        image: Image.Image,
        target_width: int,
        target_height: int
    ) -> Image.Image:
        """
        Resize image maintaining aspect ratio, then crop/pad to exact size.

        Args:
            image: PIL Image to resize
            target_width: Target width
            target_height: Target height

        Returns:
            Resized and centered PIL Image
        """
        # Calculate aspect ratios
        original_aspect = image.width / image.height
        target_aspect = target_width / target_height

        if original_aspect > target_aspect:
            # Image is wider than target - fit to width
            new_width = target_width
            new_height = int(target_width / original_aspect)
        else:
            # Image is taller than target - fit to height
            new_height = target_height
            new_width = int(target_height * original_aspect)

        # Resize image
        resized = image.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS
        )

        # If resize resulted in smaller image, we need to center it
        if new_width < target_width or new_height < target_height:
            # Create a new image with target size and paste resized image centered
            # Preserve the image mode (RGB or RGBA)
            mode = resized.mode
            if mode == 'RGBA':
                # For RGBA, create transparent background
                result = Image.new('RGBA', (target_width, target_height), (0, 0, 0, 0))
            else:
                result = Image.new('RGB', (target_width, target_height), (255, 255, 255))
            x_offset = (target_width - new_width) // 2
            y_offset = (target_height - new_height) // 2
            result.paste(resized, (x_offset, y_offset))
            return result
        elif new_width > target_width or new_height > target_height:
            # Image is larger - crop to center
            x_offset = (new_width - target_width) // 2
            y_offset = (new_height - target_height) // 2
            return resized.crop((
                x_offset,
                y_offset,
                x_offset + target_width,
                y_offset + target_height
            ))
        else:
            return resized
