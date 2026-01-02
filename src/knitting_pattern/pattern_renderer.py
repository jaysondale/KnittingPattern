"""Pattern rendering to PNG with grid lines."""

import numpy as np
from PIL import Image, ImageDraw
from .constants import DEFAULT_STITCH_SIZE, DEFAULT_GRID_LINE_WIDTH


class PatternRenderer:
    """Renders stitch grids to PNG images with visible grid lines."""

    def __init__(
        self,
        stitch_size: int = DEFAULT_STITCH_SIZE,
        grid_line_width: int = DEFAULT_GRID_LINE_WIDTH
    ):
        """
        Initialize pattern renderer.

        Args:
            stitch_size: Pixel size of each stitch (default: 20)
            grid_line_width: Width of grid lines in pixels (default: 1)
        """
        if stitch_size <= 0:
            raise ValueError("Stitch size must be positive")
        if grid_line_width < 0:
            raise ValueError("Grid line width cannot be negative")

        self.stitch_size = stitch_size
        self.grid_line_width = grid_line_width

    def render(self, grid: np.ndarray, output_path: str):
        """
        Render grid to PNG with visible grid lines.

        Args:
            grid: Numpy array of shape (height, width, 3) with RGB values
            output_path: Path where PNG file should be saved
        """
        height, width, _ = grid.shape

        # Calculate output dimensions
        output_width = width * self.stitch_size
        output_height = height * self.stitch_size

        # Create output image
        output_image = Image.new('RGB', (output_width, output_height), 'white')
        draw = ImageDraw.Draw(output_image)

        # Draw each stitch as a filled rectangle with outline
        for row in range(height):
            for col in range(width):
                # Get color for this stitch
                color = tuple(grid[row, col])

                # Calculate pixel coordinates for this stitch
                x1 = col * self.stitch_size
                y1 = row * self.stitch_size
                x2 = x1 + self.stitch_size
                y2 = y1 + self.stitch_size

                # Draw filled rectangle with black outline (grid line)
                draw.rectangle(
                    [x1, y1, x2, y2],
                    fill=color,
                    outline='black',
                    width=self.grid_line_width
                )

        # Save the image
        output_image.save(output_path, 'PNG')

    def render_optimized(self, grid: np.ndarray, output_path: str):
        """
        Optimized rendering using array operations (faster for large grids).

        Args:
            grid: Numpy array of shape (height, width, 3) with RGB values
            output_path: Path where PNG file should be saved
        """
        height, width, _ = grid.shape

        # Create scaled-up version without grid lines first
        # Repeat each pixel stitch_size times in both dimensions
        scaled = np.repeat(np.repeat(grid, self.stitch_size, axis=0), self.stitch_size, axis=1)

        # Convert to PIL Image
        output_image = Image.fromarray(scaled, 'RGB')

        # Now draw grid lines
        draw = ImageDraw.Draw(output_image)

        # Draw vertical lines
        for col in range(width + 1):
            x = col * self.stitch_size
            draw.line(
                [(x, 0), (x, height * self.stitch_size)],
                fill='black',
                width=self.grid_line_width
            )

        # Draw horizontal lines
        for row in range(height + 1):
            y = row * self.stitch_size
            draw.line(
                [(0, y), (width * self.stitch_size, y)],
                fill='black',
                width=self.grid_line_width
            )

        # Save the image
        output_image.save(output_path, 'PNG')
