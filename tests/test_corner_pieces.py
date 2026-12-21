"""Tests for corner piece generation."""
import pytest
import numpy as np
from PIL import Image
from border_creator.image_processing import extract_dominant_colors, create_corner_piece


class TestExtractDominantColors:
    """Test dominant color extraction."""

    def test_extracts_four_colors(self):
        """Test that exactly 4 dominant colors are extracted."""
        # Create an image with distinct color regions
        img_array = np.zeros((100, 100, 3), dtype=np.uint8)
        img_array[0:50, 0:50] = [255, 0, 0]    # Red
        img_array[0:50, 50:100] = [0, 255, 0]  # Green
        img_array[50:100, 0:50] = [0, 0, 255]  # Blue
        img_array[50:100, 50:100] = [255, 255, 0]  # Yellow
        img = Image.fromarray(img_array, mode='RGB')

        colors = extract_dominant_colors(img, n_colors=4)

        assert len(colors) == 4
        # Each color should be a tuple of 3 integers
        for color in colors:
            assert len(color) == 3
            assert all(isinstance(c, (int, np.integer)) for c in color)
            assert all(0 <= c <= 255 for c in color)

    def test_colors_are_different(self):
        """Test that extracted colors are distinct."""
        # Create an image with multiple colors
        img_array = np.zeros((100, 100, 3), dtype=np.uint8)
        img_array[0:33, :] = [255, 0, 0]
        img_array[33:66, :] = [0, 255, 0]
        img_array[66:100, :] = [0, 0, 255]
        img = Image.fromarray(img_array, mode='RGB')

        colors = extract_dominant_colors(img, n_colors=3)

        # Colors should be distinct (no two identical)
        assert len(colors) == len(set(colors))

    def test_works_with_single_color_image(self):
        """Test behavior with a single-color image."""
        # Create a solid red image
        img_array = np.full((100, 100, 3), [200, 50, 50], dtype=np.uint8)
        img = Image.fromarray(img_array, mode='RGB')

        colors = extract_dominant_colors(img, n_colors=4)

        # Should still return 4 colors (may be similar)
        assert len(colors) == 4


class TestCreateCornerPiece:
    """Test corner piece image generation."""

    def test_creates_square_image(self):
        """Test that corner piece is square with correct size."""
        size = 100
        color = (255, 0, 0)

        corner = create_corner_piece(size, color)

        assert corner.size == (size, size)
        assert corner.mode == 'RGB'

    def test_background_is_black(self):
        """Test that background is black."""
        size = 50
        color = (255, 0, 0)

        corner = create_corner_piece(size, color)
        corner_array = np.array(corner)

        # Check corners are black
        assert tuple(corner_array[0, 0]) == (0, 0, 0)
        assert tuple(corner_array[0, -1]) == (0, 0, 0)
        assert tuple(corner_array[-1, 0]) == (0, 0, 0)
        assert tuple(corner_array[-1, -1]) == (0, 0, 0)

    def test_center_has_colored_circle(self):
        """Test that center contains the specified color."""
        size = 100
        color = (255, 100, 50)

        corner = create_corner_piece(size, color)
        corner_array = np.array(corner)

        # Check center pixel has the color (or close to it)
        center = size // 2
        center_pixel = corner_array[center, center]

        # Should be the specified color (allowing some tolerance for anti-aliasing)
        assert np.allclose(center_pixel, color, atol=10)

    def test_circle_is_centered(self):
        """Test that colored region is centered."""
        size = 100
        color = (0, 255, 0)

        corner = create_corner_piece(size, color)
        corner_array = np.array(corner)

        # Count non-black pixels in each quadrant
        center = size // 2
        top_left = np.sum(corner_array[0:center, 0:center] != 0)
        top_right = np.sum(corner_array[0:center, center:] != 0)
        bottom_left = np.sum(corner_array[center:, 0:center] != 0)
        bottom_right = np.sum(corner_array[center:, center:] != 0)

        # All quadrants should have similar amounts of color
        # (allowing 20% tolerance for circle geometry)
        avg = (top_left + top_right + bottom_left + bottom_right) / 4
        assert all(abs(q - avg) < avg * 0.3 for q in [top_left, top_right, bottom_left, bottom_right])

    def test_different_sizes(self):
        """Test that function works with different sizes."""
        color = (100, 100, 255)

        for size in [50, 100, 200]:
            corner = create_corner_piece(size, color)
            assert corner.size == (size, size)

    def test_circle_radius_scales_with_size(self):
        """Test that circle radius is proportional to image size."""
        color = (255, 0, 255)

        small_corner = create_corner_piece(50, color)
        large_corner = create_corner_piece(100, color)

        # Count non-black pixels (colored pixels)
        small_colored = np.sum(np.array(small_corner) != 0)
        large_colored = np.sum(np.array(large_corner) != 0)

        # Larger image should have proportionally more colored pixels
        # (area scales with square of size, so roughly 4x)
        ratio = large_colored / small_colored
        assert 3.5 < ratio < 4.5  # Allow some tolerance

    def test_accepts_list_of_colors(self):
        """Test that corner piece can be created with a list of colors."""
        size = 100
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]

        corner = create_corner_piece(size, colors)

        assert corner.size == (size, size)
        assert corner.mode == 'RGB'

    def test_multiple_colors_distributed_equally(self):
        """Test that multiple colors are distributed roughly equally."""
        size = 100
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]

        corner = create_corner_piece(size, colors)
        corner_array = np.array(corner)

        # Count pixels of each color (with tolerance for exact match)
        color_counts = {i: 0 for i in range(len(colors))}

        for y in range(size):
            for x in range(size):
                pixel = tuple(corner_array[y, x])
                if pixel == (0, 0, 0):
                    continue
                # Find which color this pixel matches
                for i, color in enumerate(colors):
                    if np.allclose(pixel, color, atol=5):
                        color_counts[i] += 1
                        break

        # Each color should appear roughly equally (within 30% of average)
        total_colored = sum(color_counts.values())
        if total_colored > 0:
            expected_per_color = total_colored / len(colors)
            for count in color_counts.values():
                assert abs(count - expected_per_color) < expected_per_color * 0.3

    def test_multiple_colors_appear_in_circle_area(self):
        """Test that multiple colors only appear in the circle area, not background."""
        size = 100
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]

        corner = create_corner_piece(size, colors)
        corner_array = np.array(corner)

        # Check corners are black (outside circle)
        assert tuple(corner_array[0, 0]) == (0, 0, 0)
        assert tuple(corner_array[0, -1]) == (0, 0, 0)
        assert tuple(corner_array[-1, 0]) == (0, 0, 0)
        assert tuple(corner_array[-1, -1]) == (0, 0, 0)

        # Check center has one of the colors (not black)
        center = size // 2
        center_pixel = tuple(corner_array[center, center])
        assert center_pixel != (0, 0, 0)

        # Center pixel should be close to one of the input colors
        matches_color = False
        for color in colors:
            if np.allclose(center_pixel, color, atol=5):
                matches_color = True
                break
        assert matches_color

    def test_backward_compatibility_single_color(self):
        """Test that single color (backward compatibility) still works."""
        size = 100
        color = (255, 0, 0)

        corner = create_corner_piece(size, color)
        corner_array = np.array(corner)

        # Check center pixel has the color
        center = size // 2
        center_pixel = corner_array[center, center]
        assert np.allclose(center_pixel, color, atol=10)
