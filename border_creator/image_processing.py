"""Image processing functions for border-creator."""
import numpy as np
from PIL import Image, ImageDraw
from sklearn.cluster import KMeans


def normalize_brightness(image, clip_percentage=0.001):
    """Normalize image brightness by stretching the histogram.

    This function stretches the histogram so that the brightest pixels
    (excluding a small percentage of outliers) reach near-maximum brightness.
    This helps ensure consistent brightness across multiple images.

    Args:
        image: PIL Image object
        clip_percentage: Percentage (0-1) of brightest pixels to clip
                        to avoid stretching based on outliers (default: 0.001 = 0.1%)

    Returns:
        New PIL Image with normalized brightness
    """
    # Convert to numpy array
    img_array = np.array(image)

    # Handle both RGB and grayscale
    if len(img_array.shape) == 2:
        # Grayscale
        channels = [img_array]
        mode = 'L'
    else:
        # RGB or RGBA
        channels = [img_array[:, :, i] for i in range(img_array.shape[2])]
        mode = image.mode

    # Find the percentile value to use as the max (to avoid clipping on outliers)
    # We want to find the brightness value below which (100 - clip_percentage)% of pixels fall
    percentile = 100 * (1 - clip_percentage)

    # Calculate the max value across all channels
    max_values = [np.percentile(channel, percentile) for channel in channels]
    max_value = max(max_values)

    # Avoid division by zero
    if max_value == 0:
        return image.copy()

    # Calculate the scaling factor to stretch to near-255
    # We use 254 instead of 255 to avoid hard clipping
    scale_factor = 254.0 / max_value

    # Apply scaling to each channel
    normalized_channels = []
    for channel in channels:
        # Scale and clip to valid range
        scaled = channel.astype(np.float32) * scale_factor
        scaled = np.clip(scaled, 0, 255)
        normalized_channels.append(scaled.astype(np.uint8))

    # Reconstruct the image
    if mode == 'L':
        normalized_array = normalized_channels[0]
    else:
        normalized_array = np.stack(normalized_channels, axis=2)

    return Image.fromarray(normalized_array, mode=mode)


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


def extract_dominant_colors(image, n_colors=4):
    """Extract dominant colors from an image using K-means clustering.

    Args:
        image: PIL Image object
        n_colors: Number of dominant colors to extract (default: 4)

    Returns:
        List of tuples containing RGB values for the dominant colors
    """
    # Convert image to RGB if needed
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Convert to numpy array and reshape to list of pixels
    img_array = np.array(image)
    pixels = img_array.reshape(-1, 3)

    # Use KMeans to find dominant colors
    kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
    kmeans.fit(pixels)

    # Get cluster centers (dominant colors)
    colors = kmeans.cluster_centers_.astype(int)

    # Convert to list of tuples
    return [tuple(color) for color in colors]


def create_corner_piece(size, color, circle_ratio=0.4):
    """Create a corner piece image with a colored circle on black background.

    Args:
        size: Size of the square image (width and height)
        color: Either an RGB tuple for a single color, or a list of RGB tuples
               for multiple colors. If a list is provided, colors are distributed
               randomly and equally throughout the circle area.
        circle_ratio: Ratio of circle diameter to image size (default: 0.4)

    Returns:
        PIL Image object containing the corner piece
    """
    import random

    # Check if color is a list of colors or a single color tuple
    is_multi_color = isinstance(color, list)

    if not is_multi_color:
        # Original behavior for single color
        corner = Image.new('RGB', (size, size), (0, 0, 0))
        draw = ImageDraw.Draw(corner)

        # Calculate circle dimensions
        center = size / 2
        radius = (size * circle_ratio) / 2

        # Draw filled circle in the center
        left = center - radius
        top = center - radius
        right = center + radius
        bottom = center + radius

        draw.ellipse([left, top, right, bottom], fill=color)

        return corner

    # Multi-color behavior
    colors = color  # Rename for clarity

    # Create black background
    corner_array = np.zeros((size, size, 3), dtype=np.uint8)

    # Calculate circle dimensions
    center = size / 2.0
    radius = (size * circle_ratio) / 2.0

    # Create a list to store pixel positions that are inside the circle
    circle_pixels = []

    for y in range(size):
        for x in range(size):
            # Calculate distance from center
            dx = x - center + 0.5
            dy = y - center + 0.5
            distance = np.sqrt(dx*dx + dy*dy)

            # Check if pixel is inside the circle
            if distance <= radius:
                circle_pixels.append((y, x))

    # Shuffle the pixel positions to randomize color distribution
    random.seed(42)  # Use fixed seed for reproducibility
    random.shuffle(circle_pixels)

    # Distribute colors equally among the circle pixels
    num_pixels = len(circle_pixels)
    pixels_per_color = num_pixels // len(colors)

    for i, (y, x) in enumerate(circle_pixels):
        # Determine which color to use based on position in shuffled list
        color_index = min(i // pixels_per_color, len(colors) - 1)
        corner_array[y, x] = colors[color_index]

    return Image.fromarray(corner_array, mode='RGB')


def create_mirrored_image(image, position):
    """Create a mirrored version of an image with same dimensions as original.

    For top/bottom slices: mirrors horizontally (left-right), then resizes back
    to original dimensions (squishing the doubled width).
    For left/right slices: mirrors vertically (top-bottom), then resizes back
    to original dimensions (squishing the doubled height).

    Args:
        image: PIL Image object
        position: Position string ('top', 'bottom', 'left', 'right')

    Returns:
        PIL Image object with mirrored and resized content (same size as input)
    """
    width, height = image.size

    if position in ['top', 'bottom']:
        # Mirror horizontally (left-right)
        mirrored_half = image.transpose(Image.FLIP_LEFT_RIGHT)

        # Create new image with double width
        double_width = Image.new(image.mode, (width * 2, height))
        double_width.paste(image, (0, 0))
        double_width.paste(mirrored_half, (width, 0))

        # Resize back to original dimensions
        result = double_width.resize((width, height), Image.Resampling.LANCZOS)

    else:  # left or right
        # Mirror vertically (top-bottom)
        mirrored_half = image.transpose(Image.FLIP_TOP_BOTTOM)

        # Create new image with double height
        double_height = Image.new(image.mode, (width, height * 2))
        double_height.paste(image, (0, 0))
        double_height.paste(mirrored_half, (0, height))

        # Resize back to original dimensions
        result = double_height.resize((width, height), Image.Resampling.LANCZOS)

    return result


def invert_image(image):
    """Invert the colors of an image.

    Args:
        image: PIL Image object

    Returns:
        New PIL Image with inverted colors
    """
    # Convert to numpy array
    img_array = np.array(image)

    # Invert by subtracting from 255
    inverted_array = 255 - img_array

    # Convert back to PIL Image
    return Image.fromarray(inverted_array, mode=image.mode)


def desaturate_image(image, amount):
    """Desaturate an image by a given amount.

    Args:
        image: PIL Image object
        amount: Float between 0.0 (no change) and 1.0 (full grayscale)

    Returns:
        New PIL Image with reduced saturation
    """
    # Convert to RGB if needed
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Convert to numpy array
    img_array = np.array(image).astype(np.float32)

    # Calculate grayscale using luminosity method (same as Photoshop)
    # This uses the weighted average that matches human perception
    grayscale = (
        0.299 * img_array[:, :, 0] +
        0.587 * img_array[:, :, 1] +
        0.114 * img_array[:, :, 2]
    )

    # Expand grayscale to 3 channels
    grayscale_3ch = np.stack([grayscale, grayscale, grayscale], axis=2)

    # Blend between original and grayscale based on amount
    result = img_array * (1 - amount) + grayscale_3ch * amount

    # Clip and convert back to uint8
    result = np.clip(result, 0, 255).astype(np.uint8)

    return Image.fromarray(result, mode='RGB')


def adjust_brightness(image, factor):
    """Adjust the brightness of an image by a multiplicative factor.

    Args:
        image: PIL Image object
        factor: Brightness multiplier (0.0 = black, 1.0 = unchanged, >1.0 = brighter)

    Returns:
        New PIL Image with adjusted brightness
    """
    # Convert to numpy array
    img_array = np.array(image).astype(np.float32)

    # Multiply by factor
    result = img_array * factor

    # Clip to valid range and convert back to uint8
    result = np.clip(result, 0, 255).astype(np.uint8)

    return Image.fromarray(result, mode=image.mode)


def merge_borders_with_image(original_image, borders, gap_width=None, corners=None, background_color=None):
    """Merge border slices around the original image with gaps between.

    Creates a final composite image with the original in the center, surrounded
    by the border slices with gaps for spacing. Optionally includes corner pieces.

    Args:
        original_image: PIL Image object (the original center image)
        borders: Dictionary with keys 'top', 'bottom', 'left', 'right' containing
                border PIL Image objects
        gap_width: Width of gap between borders and image. If None, defaults to
                  1/4 of the left/right slice width (integer division)
        corners: Optional dictionary with keys 'top-left', 'top-right',
                'bottom-left', 'bottom-right' containing corner PIL Image objects
        background_color: RGB tuple for background color in gaps (default: (0, 0, 0) black)

    Returns:
        PIL Image object with borders merged around the original
    """
    # Default background color to black if not specified
    if background_color is None:
        background_color = (0, 0, 0)
    # Get dimensions
    orig_width, orig_height = original_image.size
    left_width = borders['left'].size[0]
    right_width = borders['right'].size[0]
    top_height = borders['top'].size[1]
    bottom_height = borders['bottom'].size[1]

    # Calculate gap width if not provided (1/4 of left/right width)
    if gap_width is None:
        gap_width = left_width // 4

    # Calculate total dimensions
    total_width = gap_width + left_width + gap_width + orig_width + gap_width + right_width + gap_width
    total_height = gap_width + top_height + gap_width + orig_height + gap_width + bottom_height + gap_width

    # Create canvas with specified background color
    merged = Image.new(original_image.mode, (total_width, total_height), background_color)

    # Calculate positions
    left_x = gap_width
    center_x = gap_width + left_width + gap_width
    right_x = gap_width + left_width + gap_width + orig_width + gap_width

    top_y = gap_width
    center_y = gap_width + top_height + gap_width
    bottom_y = gap_width + top_height + gap_width + orig_height + gap_width

    # Paste borders
    merged.paste(borders['top'], (center_x, top_y))
    merged.paste(borders['bottom'], (center_x, bottom_y))
    merged.paste(borders['left'], (left_x, center_y))
    merged.paste(borders['right'], (right_x, center_y))

    # Paste corner pieces if provided
    if corners:
        # Corners are positioned at the inner intersections where borders meet
        # Top-left corner: at the intersection of left and top borders
        if 'top-left' in corners:
            merged.paste(corners['top-left'], (left_x, top_y))

        # Top-right corner: at the intersection of right and top borders
        if 'top-right' in corners:
            merged.paste(corners['top-right'], (right_x, top_y))

        # Bottom-left corner: at the intersection of left and bottom borders
        if 'bottom-left' in corners:
            merged.paste(corners['bottom-left'], (left_x, bottom_y))

        # Bottom-right corner: at the intersection of right and bottom borders
        if 'bottom-right' in corners:
            merged.paste(corners['bottom-right'], (right_x, bottom_y))

    # Paste original image in center
    merged.paste(original_image, (center_x, center_y))

    return merged
