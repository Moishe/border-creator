"""Tests for merging borders around original image."""
import pytest
import numpy as np
from PIL import Image
from border_creator.image_processing import merge_borders_with_image


class TestMergeBordersWithImage:
    """Test the merge_borders_with_image function."""

    def test_creates_merged_image_with_correct_dimensions(self):
        """Test that merged image has correct dimensions."""
        # Create original image and border slices
        original = Image.new('RGB', (200, 100), color='white')

        # Create border slices (matching what extract_slices would create)
        # For 200x100 image with 1:8 ratio: left/right width = 100/8 = 12.5 -> 12px
        top = Image.new('RGB', (200, 12), color='red')
        bottom = Image.new('RGB', (200, 12), color='green')
        left = Image.new('RGB', (12, 100), color='blue')
        right = Image.new('RGB', (12, 100), color='yellow')

        borders = {
            'top': top,
            'bottom': bottom,
            'left': left,
            'right': right
        }

        merged = merge_borders_with_image(original, borders, gap_width=3)

        # Expected dimensions:
        # Width: 3 (gap) + 12 (left) + 3 (gap) + 200 (original) + 3 (gap) + 12 (right) + 3 (gap) = 236
        # Height: 3 (gap) + 12 (top) + 3 (gap) + 100 (original) + 3 (gap) + 12 (bottom) + 3 (gap) = 136
        assert merged.size == (236, 136)

    def test_uses_quarter_of_slice_dimension_for_gap(self):
        """Test that default gap is 1/4 of slice dimension."""
        original = Image.new('RGB', (160, 80), color='white')

        # Slices for 160x80 with 1:8: left/right = 10px
        top = Image.new('RGB', (160, 10), color='red')
        bottom = Image.new('RGB', (160, 10), color='green')
        left = Image.new('RGB', (10, 80), color='blue')
        right = Image.new('RGB', (10, 80), color='yellow')

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}

        # Gap should be 10 / 4 = 2.5 -> 2px (integer division)
        merged = merge_borders_with_image(original, borders)

        # Width: 2 + 10 + 2 + 160 + 2 + 10 + 2 = 188
        # Height: 2 + 10 + 2 + 80 + 2 + 10 + 2 = 108
        assert merged.size == (188, 108)

    def test_preserves_image_mode(self):
        """Test that image mode is preserved."""
        original = Image.new('RGB', (100, 100), color='white')
        top = Image.new('RGB', (100, 10), color='red')
        bottom = Image.new('RGB', (100, 10), color='green')
        left = Image.new('RGB', (10, 100), color='blue')
        right = Image.new('RGB', (10, 100), color='yellow')

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        merged = merge_borders_with_image(original, borders)

        assert merged.mode == 'RGB'

    def test_handles_custom_gap_width(self):
        """Test that custom gap width is respected."""
        original = Image.new('RGB', (100, 100), color='white')
        top = Image.new('RGB', (100, 10), color='red')
        bottom = Image.new('RGB', (100, 10), color='green')
        left = Image.new('RGB', (10, 100), color='blue')
        right = Image.new('RGB', (10, 100), color='yellow')

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        merged = merge_borders_with_image(original, borders, gap_width=5)

        # Width: 5 + 10 + 5 + 100 + 5 + 10 + 5 = 140
        # Height: 5 + 10 + 5 + 100 + 5 + 10 + 5 = 140
        assert merged.size == (140, 140)

    def test_places_borders_correctly(self):
        """Test that borders are placed in correct positions."""
        # Create a white original with distinct colored borders
        original = Image.new('RGB', (100, 100), color=(255, 255, 255))
        top = Image.new('RGB', (100, 10), color=(255, 0, 0))  # Red
        bottom = Image.new('RGB', (100, 10), color=(0, 255, 0))  # Green
        left = Image.new('RGB', (10, 100), color=(0, 0, 255))  # Blue
        right = Image.new('RGB', (10, 100), color=(255, 255, 0))  # Yellow

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        merged = merge_borders_with_image(original, borders, gap_width=2)

        # Check center is white (original image)
        center_pixel = merged.getpixel((merged.width // 2, merged.height // 2))
        assert center_pixel == (255, 255, 255)

        # Check top border area is red
        top_pixel = merged.getpixel((merged.width // 2, 5))
        assert top_pixel == (255, 0, 0)

        # Check bottom border area is green
        bottom_pixel = merged.getpixel((merged.width // 2, merged.height - 5))
        assert bottom_pixel == (0, 255, 0)

        # Check left border area is blue
        left_pixel = merged.getpixel((5, merged.height // 2))
        assert left_pixel == (0, 0, 255)

        # Check right border area is yellow
        right_pixel = merged.getpixel((merged.width - 5, merged.height // 2))
        assert right_pixel == (255, 255, 0)

    def test_includes_corner_pieces_when_provided(self):
        """Test that corner pieces are included in the merge."""
        original = Image.new('RGB', (100, 100), color=(255, 255, 255))  # White
        top = Image.new('RGB', (100, 10), color=(255, 0, 0))  # Red
        bottom = Image.new('RGB', (100, 10), color=(0, 255, 0))  # Green
        left = Image.new('RGB', (10, 100), color=(0, 0, 255))  # Blue
        right = Image.new('RGB', (10, 100), color=(255, 255, 0))  # Yellow

        # Create corner pieces (square, same size as border width)
        top_left = Image.new('RGB', (10, 10), color=(255, 0, 255))  # Magenta
        top_right = Image.new('RGB', (10, 10), color=(0, 255, 255))  # Cyan
        bottom_left = Image.new('RGB', (10, 10), color=(128, 0, 0))  # Dark red
        bottom_right = Image.new('RGB', (10, 10), color=(0, 128, 0))  # Dark green

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        corners = {
            'top-left': top_left,
            'top-right': top_right,
            'bottom-left': bottom_left,
            'bottom-right': bottom_right
        }

        merged = merge_borders_with_image(original, borders, gap_width=2, corners=corners)

        # Check that corners are present
        # Top-left corner should be magenta
        tl_pixel = merged.getpixel((5, 5))
        assert tl_pixel == (255, 0, 255)

        # Top-right corner should be cyan
        tr_pixel = merged.getpixel((merged.width - 5, 5))
        assert tr_pixel == (0, 255, 255)

        # Bottom-left corner should be dark red
        bl_pixel = merged.getpixel((5, merged.height - 5))
        assert bl_pixel == (128, 0, 0)

        # Bottom-right corner should be dark green
        br_pixel = merged.getpixel((merged.width - 5, merged.height - 5))
        assert br_pixel == (0, 128, 0)

    def test_custom_background_color(self):
        """Test that custom background color is used for gaps."""
        original = Image.new('RGB', (100, 100), color=(255, 255, 255))  # White
        top = Image.new('RGB', (100, 10), color=(255, 0, 0))  # Red
        bottom = Image.new('RGB', (100, 10), color=(0, 255, 0))  # Green
        left = Image.new('RGB', (10, 100), color=(0, 0, 255))  # Blue
        right = Image.new('RGB', (10, 100), color=(255, 255, 0))  # Yellow

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}

        # Use a custom background color (dark gray)
        merged = merge_borders_with_image(original, borders, gap_width=5, background_color=(50, 50, 50))

        # Check that gap area has the custom background color
        # Gap is at position (0, 0) in top-left corner
        gap_pixel = merged.getpixel((0, 0))
        assert gap_pixel == (50, 50, 50)

        # Check another gap position (between top border and original)
        gap_pixel2 = merged.getpixel((merged.width // 2, 15))  # In the gap below top border
        assert gap_pixel2 == (50, 50, 50)

    def test_default_background_is_black(self):
        """Test that default background color is black when not specified."""
        original = Image.new('RGB', (100, 100), color=(255, 255, 255))
        top = Image.new('RGB', (100, 10), color=(255, 0, 0))
        bottom = Image.new('RGB', (100, 10), color=(0, 255, 0))
        left = Image.new('RGB', (10, 100), color=(0, 0, 255))
        right = Image.new('RGB', (10, 100), color=(255, 255, 0))

        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        merged = merge_borders_with_image(original, borders, gap_width=5)

        # Check that gap area is black (default)
        gap_pixel = merged.getpixel((0, 0))
        assert gap_pixel == (0, 0, 0)
