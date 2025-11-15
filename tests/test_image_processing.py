import pytest
from PIL import Image
from border_creator.image_processing import extract_slices, add_border


def test_extract_slices_with_1_to_8_ratio():
    """Test extracting slices with 1:8 aspect ratio."""
    # Create a 128x64 test image
    img = Image.new('RGB', (128, 64), color='blue')

    slices = extract_slices(img, "1:8")

    # Left/Right slices use the aspect ratio: width of 8px (ratio 1:8), full height
    assert slices['left'].size == (8, 64)
    assert slices['right'].size == (8, 64)

    # Top/Bottom slices use the same height as left/right width: 8px tall, full width
    assert slices['top'].size == (128, 8)
    assert slices['bottom'].size == (128, 8)


def test_extract_slices_with_different_ratio():
    """Test extracting slices with 3:4 aspect ratio."""
    # Create a 120x80 test image
    img = Image.new('RGB', (120, 80), color='green')

    slices = extract_slices(img, "3:4")

    # Left/Right slices: width = height / ratio_denominator = 80 / 4 = 20px
    assert slices['left'].size == (20, 80)
    assert slices['right'].size == (20, 80)

    # Top/Bottom slices: height = left/right width = 20px
    assert slices['top'].size == (120, 20)
    assert slices['bottom'].size == (120, 20)


def test_extract_slices_content():
    """Test that slices contain the correct portion of the original image."""
    # Create a test image with distinct colors in each region
    img = Image.new('RGB', (100, 100), color='white')
    pixels = img.load()

    # Color the top edge red
    for x in range(100):
        for y in range(10):
            pixels[x, y] = (255, 0, 0)

    # Color the bottom edge blue
    for x in range(100):
        for y in range(90, 100):
            pixels[x, y] = (0, 0, 255)

    # Color the left edge green
    for x in range(10):
        for y in range(100):
            pixels[x, y] = (0, 255, 0)

    # Color the right edge yellow
    for x in range(90, 100):
        for y in range(100):
            pixels[x, y] = (255, 255, 0)

    # Extract with 1:10 ratio (100/10 = 10px for perpendicular dimension)
    slices = extract_slices(img, "1:10")

    # Check that top slice is primarily red (from top edge)
    top_pixels = slices['top'].load()
    assert top_pixels[50, 5] == (255, 0, 0)  # Sample a pixel from the red region

    # Check that left slice is primarily green
    left_pixels = slices['left'].load()
    assert left_pixels[5, 50] == (0, 255, 0)


def test_add_border_increases_size():
    """Test that adding a border increases the image size correctly."""
    # Create a small test image
    img = Image.new('RGB', (10, 10), color='blue')

    # Add a 5px border on all sides
    bordered = add_border(img, 5, '#FF0000')

    # New size should be (10 + 2*5, 10 + 2*5) = (20, 20)
    assert bordered.size == (20, 20)


def test_add_border_color():
    """Test that the border has the correct color."""
    # Create a small test image
    img = Image.new('RGB', (10, 10), color='blue')

    # Add a red border
    bordered = add_border(img, 3, '#FF0000')

    # Check border pixels are red
    pixels = bordered.load()
    # Top-left corner should be red
    assert pixels[0, 0] == (255, 0, 0)
    # Top-right corner should be red
    assert pixels[15, 0] == (255, 0, 0)
    # Bottom-left corner should be red
    assert pixels[0, 15] == (255, 0, 0)
    # Bottom-right corner should be red
    assert pixels[15, 15] == (255, 0, 0)

    # Check that the original content is preserved in the center
    # The original image starts at (3, 3) in the bordered image
    assert pixels[3, 3] == (0, 0, 255)  # blue from original
    assert pixels[12, 12] == (0, 0, 255)  # blue from original


def test_add_border_with_different_hex_colors():
    """Test adding borders with different hex color formats."""
    img = Image.new('RGB', (5, 5), color='white')

    # Test with full 6-digit hex
    bordered1 = add_border(img, 2, '#00FF00')
    pixels1 = bordered1.load()
    assert pixels1[0, 0] == (0, 255, 0)  # green

    # Test with another color
    bordered2 = add_border(img, 2, '#0000FF')
    pixels2 = bordered2.load()
    assert pixels2[0, 0] == (0, 0, 255)  # blue
