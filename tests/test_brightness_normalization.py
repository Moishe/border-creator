"""Tests for brightness normalization."""
import pytest
import numpy as np
from PIL import Image
from border_creator.image_processing import normalize_brightness


class TestNormalizeBrightness:
    """Test brightness normalization function."""

    def test_normalizes_dark_image(self):
        """Test that a dark image gets brightened."""
        # Create a dark image (max value 100 out of 255)
        img_array = np.full((100, 100, 3), 50, dtype=np.uint8)
        img_array[50, 50] = [100, 100, 100]  # Brightest pixel
        img = Image.fromarray(img_array, mode='RGB')

        normalized = normalize_brightness(img)
        normalized_array = np.array(normalized)

        # The brightest pixel should now be near 255
        max_value = normalized_array.max()
        assert max_value >= 250  # Allow some tolerance

    def test_normalizes_multiple_images_consistently(self):
        """Test that multiple images are normalized to similar brightness."""
        # Create images with different brightness ranges
        img1_array = np.full((100, 100, 3), 30, dtype=np.uint8)
        img1_array[50, 50] = [60, 60, 60]
        img1 = Image.fromarray(img1_array, mode='RGB')

        img2_array = np.full((100, 100, 3), 100, dtype=np.uint8)
        img2_array[50, 50] = [200, 200, 200]
        img2 = Image.fromarray(img2_array, mode='RGB')

        normalized1 = normalize_brightness(img1)
        normalized2 = normalize_brightness(img2)

        # Both should have similar max brightness
        max1 = np.array(normalized1).max()
        max2 = np.array(normalized2).max()

        # Both should be stretched to near-maximum
        assert max1 >= 250
        assert max2 >= 250

    def test_preserves_already_bright_image(self):
        """Test that an already bright image is not clipped."""
        # Create an image that's already bright
        img_array = np.full((100, 100, 3), 200, dtype=np.uint8)
        img_array[50, 50] = [255, 255, 255]
        img = Image.fromarray(img_array, mode='RGB')

        normalized = normalize_brightness(img)
        normalized_array = np.array(normalized)

        # Should maintain brightness without clipping too much
        max_value = normalized_array.max()
        assert max_value == 255

    def test_preserves_relative_brightness(self):
        """Test that relative brightness between pixels is preserved."""
        # Create an image with a known brightness gradient
        img_array = np.zeros((100, 100, 3), dtype=np.uint8)
        img_array[25, 25] = [25, 25, 25]   # Dark
        img_array[50, 50] = [50, 50, 50]   # Medium
        img_array[75, 75] = [100, 100, 100]  # Brightest
        img = Image.fromarray(img_array, mode='RGB')

        normalized = normalize_brightness(img)
        normalized_array = np.array(normalized)

        # Check that the relative ordering is preserved
        dark = normalized_array[25, 25, 0]
        medium = normalized_array[50, 50, 0]
        bright = normalized_array[75, 75, 0]

        assert dark < medium < bright

    def test_handles_grayscale_correctly(self):
        """Test normalization works with grayscale images."""
        # Create a grayscale image
        img_array = np.full((100, 100), 50, dtype=np.uint8)
        img_array[50, 50] = 100
        img = Image.fromarray(img_array, mode='L')

        normalized = normalize_brightness(img)
        normalized_array = np.array(normalized)

        # Should be stretched
        max_value = normalized_array.max()
        assert max_value >= 250

    def test_clip_percentage_parameter(self):
        """Test that clip_percentage parameter works correctly."""
        # Create an image with a bright outlier
        img_array = np.full((100, 100, 3), 50, dtype=np.uint8)
        img_array[50, 50] = [200, 200, 200]
        # Add a very bright outlier
        img_array[0, 0] = [255, 255, 255]
        img = Image.fromarray(img_array, mode='RGB')

        # With 1% clipping, should ignore the single brightest pixel
        normalized = normalize_brightness(img, clip_percentage=0.01)
        normalized_array = np.array(normalized)

        # The second-brightest pixel should be stretched toward 255
        second_brightest = normalized_array[50, 50, 0]
        assert second_brightest >= 240

    def test_does_not_modify_original_image(self):
        """Test that normalization doesn't modify the original image."""
        img_array = np.full((100, 100, 3), 50, dtype=np.uint8)
        img = Image.fromarray(img_array, mode='RGB')
        original_array = np.array(img).copy()

        _ = normalize_brightness(img)

        # Original should be unchanged
        assert np.array_equal(np.array(img), original_array)
