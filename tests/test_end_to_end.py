import pytest
from PIL import Image
from border_creator.cli import main


def test_end_to_end_with_real_image(tmp_path):
    """End-to-end test with a real image file."""
    # Create a test image file
    test_image = Image.new('RGB', (160, 80), color='purple')
    input_file = tmp_path / "artwork.jpg"
    test_image.save(input_file)

    # Run the main function
    main([
        str(input_file),
        "1:8",
        "5",
        "#00FF00"
    ])

    # Verify all output files were created
    assert (tmp_path / "artwork-top.jpg").exists()
    assert (tmp_path / "artwork-bottom.jpg").exists()
    assert (tmp_path / "artwork-left.jpg").exists()
    assert (tmp_path / "artwork-right.jpg").exists()

    # Load and verify the output files
    top_img = Image.open(tmp_path / "artwork-top.jpg")
    # Original slice: 160px wide, 10px tall (left/right width is 80/8=10px)
    # With 5px border on all sides: 170px wide, 20px tall
    assert top_img.size == (170, 20)

    # Verify border color is green (allow for JPEG compression artifacts)
    pixels = top_img.load()
    r, g, b = pixels[0, 0]
    assert r < 10  # Should be close to 0
    assert g > 245  # Should be close to 255
    assert b < 40  # Should be close to 0 (JPEG may have artifacts)

    # Verify left slice
    left_img = Image.open(tmp_path / "artwork-left.jpg")
    # Original slice: 10px wide (80/8), 80px tall
    # With 5px border: 20px wide, 90px tall
    assert left_img.size == (20, 90)


def test_end_to_end_with_png(tmp_path):
    """End-to-end test with PNG format."""
    # Create a PNG test image
    test_image = Image.new('RGB', (100, 100), color='blue')
    input_file = tmp_path / "test.png"
    test_image.save(input_file)

    # Run the main function with different parameters
    main([
        str(input_file),
        "1:10",
        "3",
        "#FF0000"
    ])

    # Verify PNG outputs
    assert (tmp_path / "test-top.png").exists()
    assert (tmp_path / "test-bottom.png").exists()
    assert (tmp_path / "test-left.png").exists()
    assert (tmp_path / "test-right.png").exists()

    # Verify dimensions
    top_img = Image.open(tmp_path / "test-top.png")
    # Original slice: 100px wide, 10px tall (100/10)
    # With 3px border: 106px wide, 16px tall
    assert top_img.size == (106, 16)

    # Verify red border
    pixels = top_img.load()
    assert pixels[0, 0] == (255, 0, 0)
