import pytest
import os
from pathlib import Path
from PIL import Image
from border_creator.file_operations import save_slices, generate_output_filename


def test_generate_output_filename_jpg():
    """Test generating output filenames for JPG files."""
    assert generate_output_filename("test.jpg", "top") == "test-top.jpg"
    assert generate_output_filename("test.jpg", "bottom") == "test-bottom.jpg"
    assert generate_output_filename("test.jpg", "left") == "test-left.jpg"
    assert generate_output_filename("test.jpg", "right") == "test-right.jpg"


def test_generate_output_filename_png():
    """Test generating output filenames for PNG files."""
    assert generate_output_filename("image.png", "top") == "image-top.png"
    assert generate_output_filename("image.png", "bottom") == "image-bottom.png"


def test_generate_output_filename_with_path():
    """Test generating output filenames with directory paths."""
    assert generate_output_filename("/path/to/file.jpg", "top") == "/path/to/file-top.jpg"
    assert generate_output_filename("relative/path/image.png", "left") == "relative/path/image-left.png"


def test_save_slices(tmp_path):
    """Test saving slices to files with correct naming."""
    # Create test images for slices
    slices = {
        'top': Image.new('RGB', (100, 10), color='red'),
        'bottom': Image.new('RGB', (100, 10), color='blue'),
        'left': Image.new('RGB', (10, 100), color='green'),
        'right': Image.new('RGB', (10, 100), color='yellow')
    }

    # Create a test input filename in the tmp directory
    input_file = tmp_path / "original.jpg"

    # Save the slices
    output_files = save_slices(slices, str(input_file))

    # Check that all expected files were created
    assert (tmp_path / "original-top.jpg").exists()
    assert (tmp_path / "original-bottom.jpg").exists()
    assert (tmp_path / "original-left.jpg").exists()
    assert (tmp_path / "original-right.jpg").exists()

    # Check that the function returns the correct filenames
    assert str(tmp_path / "original-top.jpg") in output_files
    assert str(tmp_path / "original-bottom.jpg") in output_files
    assert str(tmp_path / "original-left.jpg") in output_files
    assert str(tmp_path / "original-right.jpg") in output_files

    # Verify the saved images are correct
    saved_top = Image.open(tmp_path / "original-top.jpg")
    assert saved_top.size == (100, 10)


def test_save_slices_preserves_format(tmp_path):
    """Test that save_slices preserves the input file format."""
    slices = {
        'top': Image.new('RGB', (50, 5), color='red'),
        'bottom': Image.new('RGB', (50, 5), color='blue'),
        'left': Image.new('RGB', (5, 50), color='green'),
        'right': Image.new('RGB', (5, 50), color='yellow')
    }

    # Test with PNG
    input_file = tmp_path / "test.png"
    save_slices(slices, str(input_file))

    assert (tmp_path / "test-top.png").exists()
    assert (tmp_path / "test-bottom.png").exists()
    assert (tmp_path / "test-left.png").exists()
    assert (tmp_path / "test-right.png").exists()
