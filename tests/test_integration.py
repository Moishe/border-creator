import pytest
from PIL import Image
from border_creator.image_processing import extract_slices, add_border
from border_creator.file_operations import save_slices


def test_full_workflow_integration(tmp_path):
    """Integration test for the full workflow: extract, border, save."""
    # Create a test image
    original_image = Image.new('RGB', (128, 64), color='blue')

    # Step 1: Extract slices
    slices = extract_slices(original_image, "1:8")

    # Verify slices were extracted correctly
    # Left/right: 64/8 = 8px wide
    assert slices['left'].size == (8, 64)
    assert slices['right'].size == (8, 64)
    # Top/bottom: same height as left/right width = 8px tall
    assert slices['top'].size == (128, 8)
    assert slices['bottom'].size == (128, 8)

    # Step 2: Add borders to each slice
    bordered_slices = {}
    for position, slice_img in slices.items():
        bordered_slices[position] = add_border(slice_img, 5, '#FF0000')

    # Verify borders were added
    assert bordered_slices['top'].size == (138, 18)  # 128+10, 8+10
    assert bordered_slices['bottom'].size == (138, 18)
    assert bordered_slices['left'].size == (18, 74)  # 8+10, 64+10
    assert bordered_slices['right'].size == (18, 74)

    # Step 3: Save the slices
    input_file = tmp_path / "test.jpg"
    output_files = save_slices(bordered_slices, str(input_file))

    # Verify files were saved
    assert len(output_files) == 4
    assert (tmp_path / "test-top.jpg").exists()
    assert (tmp_path / "test-bottom.jpg").exists()
    assert (tmp_path / "test-left.jpg").exists()
    assert (tmp_path / "test-right.jpg").exists()

    # Verify saved images have correct dimensions
    saved_top = Image.open(tmp_path / "test-top.jpg")
    assert saved_top.size == (138, 18)


def test_workflow_with_different_parameters(tmp_path):
    """Test workflow with different aspect ratio and border settings."""
    # Create a larger test image
    original_image = Image.new('RGB', (200, 100), color='green')

    # Extract with different ratio
    slices = extract_slices(original_image, "1:10")

    # Verify slices
    # Left/right: 100/10 = 10px wide
    assert slices['left'].size == (10, 100)
    # Top/bottom: same height as left/right width = 10px tall
    assert slices['top'].size == (200, 10)

    # Add thicker borders with different color
    bordered_slices = {}
    for position, slice_img in slices.items():
        bordered_slices[position] = add_border(slice_img, 10, '#0000FF')

    # Verify border dimensions
    assert bordered_slices['top'].size == (220, 30)  # 200+20, 10+20
    assert bordered_slices['left'].size == (30, 120)  # 10+20, 100+20

    # Verify border color (blue)
    pixels = bordered_slices['top'].load()
    assert pixels[0, 0] == (0, 0, 255)

    # Save
    input_file = tmp_path / "image.png"
    output_files = save_slices(bordered_slices, str(input_file))

    # Verify PNG files were created
    assert (tmp_path / "image-top.png").exists()
    assert (tmp_path / "image-left.png").exists()
