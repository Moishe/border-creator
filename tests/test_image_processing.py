import pytest
from PIL import Image
from border_creator.image_processing import extract_slices, add_border, invert_image, desaturate_image, adjust_brightness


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


def test_invert_image_inverts_colors():
    """Test that invert_image inverts the colors correctly."""
    # Create a test image with known colors
    img = Image.new('RGB', (2, 2), color='white')
    pixels = img.load()
    pixels[0, 0] = (255, 0, 0)  # red
    pixels[1, 0] = (0, 255, 0)  # green
    pixels[0, 1] = (0, 0, 255)  # blue
    pixels[1, 1] = (128, 128, 128)  # gray

    inverted = invert_image(img)
    inv_pixels = inverted.load()

    # Red (255, 0, 0) should become cyan (0, 255, 255)
    assert inv_pixels[0, 0] == (0, 255, 255)
    # Green (0, 255, 0) should become magenta (255, 0, 255)
    assert inv_pixels[1, 0] == (255, 0, 255)
    # Blue (0, 0, 255) should become yellow (255, 255, 0)
    assert inv_pixels[0, 1] == (255, 255, 0)
    # Gray (128, 128, 128) should become (127, 127, 127)
    assert inv_pixels[1, 1] == (127, 127, 127)


def test_invert_image_does_not_modify_original():
    """Test that invert_image does not modify the original image."""
    img = Image.new('RGB', (2, 2), color=(100, 150, 200))
    original_pixels = img.load()
    original_color = original_pixels[0, 0]

    inverted = invert_image(img)

    # Original should be unchanged
    assert original_pixels[0, 0] == original_color


def test_desaturate_image_full_desaturation():
    """Test that desaturate_image with amount=1.0 creates grayscale."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (255, 0, 0)  # red
    pixels[1, 0] = (0, 255, 0)  # green
    pixels[0, 1] = (0, 0, 255)  # blue
    pixels[1, 1] = (128, 200, 50)  # mixed color

    desaturated = desaturate_image(img, 1.0)
    desat_pixels = desaturated.load()

    # All pixels should be grayscale (R == G == B)
    assert desat_pixels[0, 0][0] == desat_pixels[0, 0][1] == desat_pixels[0, 0][2]
    assert desat_pixels[1, 0][0] == desat_pixels[1, 0][1] == desat_pixels[1, 0][2]
    assert desat_pixels[0, 1][0] == desat_pixels[0, 1][1] == desat_pixels[0, 1][2]
    assert desat_pixels[1, 1][0] == desat_pixels[1, 1][1] == desat_pixels[1, 1][2]


def test_desaturate_image_no_desaturation():
    """Test that desaturate_image with amount=0.0 leaves image unchanged."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (255, 0, 0)  # red
    pixels[1, 0] = (0, 255, 0)  # green

    desaturated = desaturate_image(img, 0.0)
    desat_pixels = desaturated.load()

    # Colors should be unchanged
    assert desat_pixels[0, 0] == (255, 0, 0)
    assert desat_pixels[1, 0] == (0, 255, 0)


def test_desaturate_image_partial_desaturation():
    """Test that desaturate_image with amount=0.5 creates partial desaturation."""
    img = Image.new('RGB', (1, 1))
    pixels = img.load()
    pixels[0, 0] = (255, 0, 0)  # pure red

    desaturated = desaturate_image(img, 0.5)
    desat_pixels = desaturated.load()

    r, g, b = desat_pixels[0, 0]
    # With 50% desaturation, R should still be highest, but G and B should increase
    assert r > g
    assert r > b
    assert g == b  # G and B should be equal (moving toward grayscale)
    # R should be less than original 255 but more than the grayscale value
    assert 0 < r < 255


def test_desaturate_image_does_not_modify_original():
    """Test that desaturate_image does not modify the original image."""
    img = Image.new('RGB', (2, 2), color=(100, 150, 200))
    original_pixels = img.load()
    original_color = original_pixels[0, 0]

    desaturated = desaturate_image(img, 0.5)

    # Original should be unchanged
    assert original_pixels[0, 0] == original_color


def test_adjust_brightness_reduces_brightness():
    """Test that adjust_brightness reduces brightness with factor < 1.0."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (200, 100, 50)
    pixels[1, 0] = (150, 150, 150)

    adjusted = adjust_brightness(img, 0.5)
    adj_pixels = adjusted.load()

    # All values should be halved
    assert adj_pixels[0, 0] == (100, 50, 25)
    assert adj_pixels[1, 0] == (75, 75, 75)


def test_adjust_brightness_no_change_at_one():
    """Test that adjust_brightness with factor=1.0 leaves image unchanged."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (200, 100, 50)
    pixels[1, 0] = (150, 150, 150)

    adjusted = adjust_brightness(img, 1.0)
    adj_pixels = adjusted.load()

    # Values should be unchanged
    assert adj_pixels[0, 0] == (200, 100, 50)
    assert adj_pixels[1, 0] == (150, 150, 150)


def test_adjust_brightness_increases_brightness():
    """Test that adjust_brightness can increase brightness with factor > 1.0."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (100, 50, 25)

    adjusted = adjust_brightness(img, 2.0)
    adj_pixels = adjusted.load()

    # Values should be doubled but clamped to 255
    assert adj_pixels[0, 0] == (200, 100, 50)


def test_adjust_brightness_clamps_to_255():
    """Test that adjust_brightness clamps values at 255."""
    img = Image.new('RGB', (1, 1))
    pixels = img.load()
    pixels[0, 0] = (200, 200, 200)

    adjusted = adjust_brightness(img, 2.0)
    adj_pixels = adjusted.load()

    # Values should be clamped at 255
    assert adj_pixels[0, 0] == (255, 255, 255)


def test_adjust_brightness_to_black():
    """Test that adjust_brightness with factor=0.0 creates black image."""
    img = Image.new('RGB', (2, 2))
    pixels = img.load()
    pixels[0, 0] = (200, 100, 50)
    pixels[1, 0] = (150, 150, 150)

    adjusted = adjust_brightness(img, 0.0)
    adj_pixels = adjusted.load()

    # All values should be 0
    assert adj_pixels[0, 0] == (0, 0, 0)
    assert adj_pixels[1, 0] == (0, 0, 0)


def test_adjust_brightness_does_not_modify_original():
    """Test that adjust_brightness does not modify the original image."""
    img = Image.new('RGB', (2, 2), color=(100, 150, 200))
    original_pixels = img.load()
    original_color = original_pixels[0, 0]

    adjusted = adjust_brightness(img, 0.5)

    # Original should be unchanged
    assert original_pixels[0, 0] == original_color
