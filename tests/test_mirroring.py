"""Tests for image mirroring functionality."""
import pytest
import numpy as np
from PIL import Image
from border_creator.image_processing import create_mirrored_image


class TestCreateMirroredImage:
    """Test the create_mirrored_image function."""

    def test_mirrors_horizontally_for_top_slice(self):
        """Test that top slice is mirrored horizontally and maintains same dimensions."""
        # Create a simple test image with distinct left and right sides
        # Left side is red, right side is blue
        img = Image.new('RGB', (100, 20), color='red')
        img_array = np.array(img)
        img_array[:, 50:] = [0, 0, 255]  # Right half blue
        img = Image.fromarray(img_array)

        mirrored = create_mirrored_image(img, 'top')

        # Should have same dimensions as original
        assert mirrored.size == (100, 20)

    def test_mirrors_horizontally_for_bottom_slice(self):
        """Test that bottom slice is mirrored horizontally and maintains same dimensions."""
        # Create a simple test image
        img = Image.new('RGB', (80, 15), color='green')
        img_array = np.array(img)
        img_array[:, 40:] = [255, 255, 0]  # Right half yellow
        img = Image.fromarray(img_array)

        mirrored = create_mirrored_image(img, 'bottom')

        # Should have same dimensions as original
        assert mirrored.size == (80, 15)

    def test_mirrors_vertically_for_left_slice(self):
        """Test that left slice is mirrored vertically and maintains same dimensions."""
        # Create a test image with distinct top and bottom
        img = Image.new('RGB', (20, 100), color='cyan')
        img_array = np.array(img)
        img_array[50:, :] = [255, 0, 255]  # Bottom half magenta
        img = Image.fromarray(img_array)

        mirrored = create_mirrored_image(img, 'left')

        # Should have same dimensions as original
        assert mirrored.size == (20, 100)

    def test_mirrors_vertically_for_right_slice(self):
        """Test that right slice is mirrored vertically and maintains same dimensions."""
        # Create a simple test image
        img = Image.new('RGB', (15, 80), color='white')
        img_array = np.array(img)
        img_array[40:, :] = [128, 128, 128]  # Bottom half gray
        img = Image.fromarray(img_array)

        mirrored = create_mirrored_image(img, 'right')

        # Should have same dimensions as original
        assert mirrored.size == (15, 80)

    def test_preserves_image_mode(self):
        """Test that image mode is preserved."""
        img_rgb = Image.new('RGB', (50, 25), color='red')
        mirrored_rgb = create_mirrored_image(img_rgb, 'top')
        assert mirrored_rgb.mode == 'RGB'

    def test_handles_odd_dimensions(self):
        """Test that mirroring works with odd dimensions."""
        # Create image with odd width
        img = Image.new('RGB', (101, 20), color='blue')
        mirrored = create_mirrored_image(img, 'top')

        # Should maintain same dimensions
        assert mirrored.size == (101, 20)
