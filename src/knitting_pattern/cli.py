"""CLI interface for knitting pattern generator."""

import click
from pathlib import Path
from .color_matcher import ColorMatcher
from .color_extractor import ColorExtractor
from .image_processor import ImageProcessor
from .grid_generator import GridGenerator
from .pattern_renderer import PatternRenderer


@click.group()
def cli():
    """Knitting Pattern Generator - Create knitting patterns from images."""
    pass


@cli.command()
@click.option(
    '--width',
    required=True,
    type=int,
    help='Width of the pattern in stitches'
)
@click.option(
    '--height',
    required=True,
    type=int,
    help='Height of the pattern in stitches'
)
@click.option(
    '--image',
    required=True,
    type=click.Path(exists=True),
    help='Path to the image file to use in the pattern'
)
@click.option(
    '--border-top-bottom',
    required=True,
    type=int,
    help='Width of the border on top and bottom in rows/stitches'
)
@click.option(
    '--border-left-right',
    required=True,
    type=int,
    help='Width of the border on left and right in stitches'
)
@click.option(
    '--background-color',
    required=True,
    type=str,
    help='Color name for the background (e.g., "white", "light grey")'
)
@click.option(
    '--border-color',
    required=True,
    type=str,
    help='Color name for the border (e.g., "navy", "dark grey")'
)
@click.option(
    '--image-size',
    required=True,
    type=click.Choice(['small', 'medium', 'large'], case_sensitive=False),
    help='Size of the image in the pattern'
)
@click.option(
    '--num-colors',
    required=True,
    type=int,
    help='Number of colors to extract from the image'
)
@click.option(
    '--output',
    default='pattern.png',
    type=click.Path(),
    help='Output file path (default: pattern.png)'
)
@click.option(
    '--stitch-size',
    default=20,
    type=int,
    help='Size of each stitch in pixels (default: 20)'
)
def pattern(
    width,
    height,
    image,
    border_top_bottom,
    border_left_right,
    background_color,
    border_color,
    image_size,
    num_colors,
    output,
    stitch_size
):
    """Generate a knitting pattern from an image."""
    try:
        # Validate inputs
        _validate_inputs(width, height, border_top_bottom, border_left_right, num_colors)

        click.echo(f"Generating knitting pattern...")
        click.echo(f"  Grid size: {width} x {height} stitches")
        click.echo(f"  Border: {border_top_bottom} rows (top/bottom), {border_left_right} stitches (left/right) ({border_color})")
        click.echo(f"  Background: {background_color}")
        click.echo(f"  Image size: {image_size}")
        click.echo(f"  Colors: {num_colors}")

        # Initialize components
        color_matcher = ColorMatcher()
        color_extractor = ColorExtractor(num_colors)
        image_processor = ImageProcessor()
        grid_generator = GridGenerator(width, height)
        pattern_renderer = PatternRenderer(stitch_size=stitch_size)

        # Step 1: Load and validate colors
        click.echo("\nStep 1: Loading colors...")
        try:
            border_rgb = color_matcher.get_color_rgb(border_color)
            background_rgb = color_matcher.get_color_rgb(background_color)
        except ValueError as e:
            raise click.ClickException(str(e))

        # Step 2: Load image
        click.echo("Step 2: Loading image...")
        try:
            loaded_image = image_processor.load_image(image)
        except Exception as e:
            raise click.ClickException(f"Failed to load image: {e}")

        # Step 3: Extract colors from image
        click.echo(f"Step 3: Extracting {num_colors} colors from image...")
        image_palette = color_extractor.extract_colors(loaded_image)
        click.echo(f"  Extracted colors: {len(image_palette)}")

        # Step 4: Generate grid
        click.echo("Step 4: Generating stitch grid...")
        grid = grid_generator.create_grid(
            border_top_bottom=border_top_bottom,
            border_left_right=border_left_right,
            border_color=border_rgb,
            background_color=background_rgb,
            image=loaded_image,
            image_palette=image_palette,
            image_size=image_size
        )

        # Step 5: Render to PNG
        click.echo(f"Step 5: Rendering pattern to {output}...")
        pattern_renderer.render(grid, output)

        click.echo(f"\n✓ Pattern generated successfully: {output}")
        click.echo(f"  Output size: {width * stitch_size} x {height * stitch_size} pixels")

    except click.ClickException:
        raise
    except Exception as e:
        raise click.ClickException(f"Unexpected error: {e}")


def _validate_inputs(width, height, border_top_bottom, border_left_right, num_colors):
    """Validate CLI inputs."""
    if width <= 0:
        raise click.ClickException("Width must be positive")
    if height <= 0:
        raise click.ClickException("Height must be positive")
    if border_top_bottom < 0:
        raise click.ClickException("Border top/bottom cannot be negative")
    if border_left_right < 0:
        raise click.ClickException("Border left/right cannot be negative")
    if border_left_right * 2 >= width:
        raise click.ClickException(
            f"Border left/right ({border_left_right}) is too large for grid width ({width}). "
            f"Border must be less than {width // 2}"
        )
    if border_top_bottom * 2 >= height:
        raise click.ClickException(
            f"Border top/bottom ({border_top_bottom}) is too large for grid height ({height}). "
            f"Border must be less than {height // 2}"
        )
    if num_colors <= 0:
        raise click.ClickException("Number of colors must be positive")


if __name__ == '__main__':
    cli()
