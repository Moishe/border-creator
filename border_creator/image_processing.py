"""Image processing functions for border-creator."""


def extract_slices(image, aspect_ratio):
    """Extract border slices from an image based on aspect ratio.

    The aspect ratio is applied to left/right slices to determine their width.
    Top/bottom slices use the same height as the left/right width, ensuring
    consistent slice dimensions across all four edges.

    Args:
        image: PIL Image object
        aspect_ratio: String in format "a:b" (e.g., "1:8")
            For a 128x64 image with ratio "1:8":
            - Left/right width: 64/8 = 8px
            - Top/bottom height: 8px (same as left/right width)

    Returns:
        Dictionary with keys 'top', 'bottom', 'left', 'right' containing
        the respective border slice images.
    """
    width, height = image.size

    # Parse the aspect ratio
    ratio_parts = aspect_ratio.split(':')
    ratio_numerator = int(ratio_parts[0])
    ratio_denominator = int(ratio_parts[1])

    # Calculate slice dimensions
    # For left/right: full height, width = height / ratio_denominator
    left_right_width = height // ratio_denominator

    # For top/bottom: use the same dimension as left/right width
    top_bottom_height = left_right_width

    # Extract slices
    # Top: from (0, 0) to (width, top_bottom_height)
    top_slice = image.crop((0, 0, width, top_bottom_height))

    # Bottom: from (0, height - top_bottom_height) to (width, height)
    bottom_slice = image.crop((0, height - top_bottom_height, width, height))

    # Left: from (0, 0) to (left_right_width, height)
    left_slice = image.crop((0, 0, left_right_width, height))

    # Right: from (width - left_right_width, 0) to (width, height)
    right_slice = image.crop((width - left_right_width, 0, width, height))

    return {
        'top': top_slice,
        'bottom': bottom_slice,
        'left': left_slice,
        'right': right_slice
    }


def add_border(image, border_width, border_color):
    """Add a solid color border to an image on all sides.

    Args:
        image: PIL Image object
        border_width: Width of the border in pixels
        border_color: Hex color string (e.g., "#FF0000")

    Returns:
        New PIL Image with border added
    """
    from PIL import Image, ImageDraw

    # Parse hex color to RGB tuple
    hex_color = border_color.lstrip('#')
    rgb_color = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    # Calculate new dimensions
    old_width, old_height = image.size
    new_width = old_width + 2 * border_width
    new_height = old_height + 2 * border_width

    # Create new image with border color as background
    bordered_image = Image.new('RGB', (new_width, new_height), rgb_color)

    # Paste the original image in the center
    bordered_image.paste(image, (border_width, border_width))

    return bordered_image
