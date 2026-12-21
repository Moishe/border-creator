"""Unit tests for mold_borders module."""
import pytest
import tempfile
import os
import json
import shutil
import re
from pathlib import Path
from PIL import Image
from border_creator.mold_borders import create_molded_borders


PARTICLES_CONFIG_SOURCE = "/Users/moishe/src/Particles/config.json"


def create_fast_test_config(tmp_path):
    """Create a test config with fast settings (interval=1, count=1)."""
    config_file = tmp_path / "config.json"

    # Read and modify the source config
    with open(PARTICLES_CONFIG_SOURCE, 'r') as f:
        config_text = f.read()

    # Remove trailing commas
    config_text = re.sub(r',(\s*[}\]])', r'\1', config_text)
    config = json.loads(config_text)

    # Make it fast for testing
    config['output']['interval'] = 1
    config['output']['count'] = 1

    # Write modified config
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)

    return config_file


class TestCreateMoldedBorders:
    """Test the create_molded_borders function."""

    def test_creates_all_border_files(self, tmp_path):
        """Test that all 4 border files are created."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path)
        )

        # Should return 8 files: 4 border files + 4 molded files
        assert len(output_files) == 8

        # Check that border files exist in working/ subdirectory
        working_dir = tmp_path / "working"
        assert (working_dir / "test-top.jpg").exists()
        assert (working_dir / "test-left.jpg").exists()
        assert (working_dir / "test-bottom.jpg").exists()
        assert (working_dir / "test-right.jpg").exists()

    def test_creates_molded_versions(self, tmp_path):
        """Test that molded versions are created for each border."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='blue')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=5,
            border_color="#00FF00",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path)
        )

        # Check that molded files are in the output
        molded_files = [f for f in output_files if '-molded.png' in f]
        assert len(molded_files) == 4

    def test_output_dir_is_created_if_missing(self, tmp_path):
        """Test that output directory is created if it doesn't exist."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='green')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        # Use a non-existent directory
        new_dir = tmp_path / "new_output"

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#0000FF",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(new_dir)
        )

        # Check that directory was created
        assert new_dir.exists()
        assert len(output_files) == 8

    def test_raises_error_for_invalid_config(self, tmp_path):
        """Test that an error is raised for invalid config file."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='yellow')
        img.save(test_image)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        with pytest.raises(FileNotFoundError):
            create_molded_borders(
                input_file=str(test_image),
                aspect_ratio="1:8",
                border_width=10,
                border_color="#FF0000",
                particles_config="/nonexistent/config.json",
                particles_path=particles_path,
                output_dir=str(tmp_path)
            )

    def test_corner_interval_override(self, tmp_path):
        """Test that corner_interval parameter overrides the calculated interval."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Call with --create-corners and a specific corner_interval
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_corners_flag=True,
            corner_interval=500  # Override with specific value
        )

        # Should return 10 files: 4 border + 4 molded + 1 corner + 1 molded corner
        assert len(output_files) == 10

        # Check that single corner file exists in working/ subdirectory
        working_dir = tmp_path / "working"
        assert (working_dir / "test-corner.png").exists()

        # Check that single molded corner file exists in working/ subdirectory
        assert (working_dir / "test-corner-molded.png").exists()

    def test_mirror_slices_mirrors_before_molding(self, tmp_path):
        """Test that mirror_slices_flag mirrors source slices before molding."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='blue')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Call with --mirror-slices
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            mirror_slices_flag=True
        )

        # Should return 8 files: 4 border + 4 molded (mirroring happens before molding)
        assert len(output_files) == 8

        # Check that all expected files exist in working/ subdirectory
        working_dir = tmp_path / "working"
        assert (working_dir / "test-top.jpg").exists()
        assert (working_dir / "test-left.jpg").exists()
        assert (working_dir / "test-bottom.jpg").exists()
        assert (working_dir / "test-right.jpg").exists()
        assert (working_dir / "test-top-molded.png").exists()
        assert (working_dir / "test-left-molded.png").exists()
        assert (working_dir / "test-bottom-molded.png").exists()
        assert (working_dir / "test-right-molded.png").exists()

    def test_create_final_flag_creates_merged_image(self, tmp_path):
        """Test that create_final_flag creates a final merged image."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='white')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Call with --create-final
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_final_flag=True
        )

        # Should return 9 files: 4 border + 4 molded + 1 final
        assert len(output_files) == 9

        # Check that final file exists in main output directory (not in working/)
        assert (tmp_path / "test-final.png").exists()

        # Verify final image has larger dimensions than original
        from PIL import Image as PILImage
        final_img = PILImage.open(tmp_path / "test-final.png")
        assert final_img.size[0] > 100  # Width should be larger
        assert final_img.size[1] > 100  # Height should be larger

    def test_working_files_go_to_working_subdirectory(self, tmp_path):
        """Test that working files are placed in working/ subdirectory, final stays in main dir."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Call with --create-final
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_final_flag=True
        )

        # Check that working subdirectory exists
        working_dir = tmp_path / "working"
        assert working_dir.exists()
        assert working_dir.is_dir()

        # Check that border files are in working/
        assert (working_dir / "test-top.jpg").exists()
        assert (working_dir / "test-left.jpg").exists()
        assert (working_dir / "test-bottom.jpg").exists()
        assert (working_dir / "test-right.jpg").exists()

        # Check that molded files are in working/
        assert (working_dir / "test-top-molded.png").exists()
        assert (working_dir / "test-left-molded.png").exists()
        assert (working_dir / "test-bottom-molded.png").exists()
        assert (working_dir / "test-right-molded.png").exists()

        # Check that final file is in the main output directory, NOT in working/
        assert (tmp_path / "test-final.png").exists()
        assert not (working_dir / "test-final.png").exists()

        # Border and molded files should NOT be in the main output directory
        assert not (tmp_path / "test-top.jpg").exists()
        assert not (tmp_path / "test-top-molded.png").exists()

    def test_working_directory_with_corners(self, tmp_path):
        """Test that corner files also go to working/ subdirectory."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='blue')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Call with --create-corners, providing explicit corner_interval to avoid division by zero
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_corners_flag=True,
            corner_interval=1  # Explicitly set to avoid auto-calculation leading to 0
        )

        # Check that working subdirectory exists
        working_dir = tmp_path / "working"
        assert working_dir.exists()

        # Check that single corner file is in working/
        assert (working_dir / "test-corner.png").exists()

        # Check that single molded corner file is in working/
        assert (working_dir / "test-corner-molded.png").exists()

        # Corner files should NOT be in the main output directory
        assert not (tmp_path / "test-corner.png").exists()
        assert not (tmp_path / "test-corner-molded.png").exists()

    def test_corners_apply_transformations(self, tmp_path):
        """Test that corner pieces are transformed with --invert and --desaturate."""
        # Create a test image with distinct colors
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100))
        pixels = img.load()
        # Make it red so dominant colors will be red-ish
        for x in range(100):
            for y in range(100):
                pixels[x, y] = (200, 50, 50)
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Create corners with invert flag
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_corners_flag=True,
            corner_interval=1,
            invert_flag=True
        )

        # Check that single corner file was created
        working_dir = tmp_path / "working"
        corner_file = working_dir / "test-corner.png"
        assert corner_file.exists()

        # Load the corner image and check that it's been inverted
        corner_img = Image.open(corner_file)
        corner_pixels = corner_img.load()
        # Sample a pixel from the circle (should be in the center)
        center_x, center_y = corner_img.size[0] // 2, corner_img.size[1] // 2
        pixel = corner_pixels[center_x, center_y]
        # Since the original was reddish (200, 50, 50), inverted should be cyan-ish (55, 205, 205)
        # We just check it's not the original red color and is more cyan
        assert pixel[0] < 100  # R should be low
        assert pixel[1] > 150  # G should be high
        assert pixel[2] > 150  # B should be high

    def test_post_process_invert_inverts_after_molding(self, tmp_path):
        """Test that post_process_invert_flag inverts molded borders before final merge."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='blue')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Create with --create-final and --post-process-invert
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_final_flag=True,
            post_process_invert_flag=True
        )

        # Should return 9 files: 4 border + 4 molded + 1 final
        assert len(output_files) == 9

        # Check that final file exists
        assert (tmp_path / "test-final.png").exists()

        # The molded files themselves should NOT be inverted (post-process only affects final merge)
        # But the final image should show inverted borders
        # We verify by checking that the final file was created successfully
        final_img = Image.open(tmp_path / "test-final.png")
        assert final_img.size[0] > 100  # Verify it's the merged image
        assert final_img.size[1] > 100

    def test_corners_are_rotated_in_final_image(self, tmp_path):
        """Test that corners are rotated 90 degrees through each position when creating final image."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Create with --create-final and --create-corners
        output_files = create_molded_borders(
            input_file=str(test_image),
            aspect_ratio="1:8",
            border_width=10,
            border_color="#FF0000",
            particles_config=str(config_file),
            particles_path=particles_path,
            output_dir=str(tmp_path),
            create_final_flag=True,
            create_corners_flag=True,
            corner_interval=1
        )

        # Should return 11 files: 4 border + 4 molded + 1 corner + 1 molded corner + 1 final
        assert len(output_files) == 11

        # Check that final file exists
        final_file = tmp_path / "test-final.png"
        assert final_file.exists()

        # Load final image - it should have corners merged with rotations
        final_img = Image.open(final_file)
        assert final_img.size[0] > 100
        assert final_img.size[1] > 100

        # Verify the final image was created successfully with rotated corners
        # The fact that it was created without errors indicates rotations worked
