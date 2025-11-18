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

        # Check that border files exist
        assert (tmp_path / "test-top.jpg").exists()
        assert (tmp_path / "test-left.jpg").exists()
        assert (tmp_path / "test-bottom.jpg").exists()
        assert (tmp_path / "test-right.jpg").exists()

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

        # Should return 16 files: 4 border + 4 molded + 4 corner + 4 molded corner
        assert len(output_files) == 16

        # Check that corner files exist
        assert (tmp_path / "test-top-left.png").exists()
        assert (tmp_path / "test-top-right.png").exists()
        assert (tmp_path / "test-bottom-left.png").exists()
        assert (tmp_path / "test-bottom-right.png").exists()

        # Check that molded corner files exist
        assert (tmp_path / "test-top-left-molded.png").exists()
        assert (tmp_path / "test-top-right-molded.png").exists()
        assert (tmp_path / "test-bottom-left-molded.png").exists()
        assert (tmp_path / "test-bottom-right-molded.png").exists()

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

        # Check that all expected files exist
        assert (tmp_path / "test-top.jpg").exists()
        assert (tmp_path / "test-left.jpg").exists()
        assert (tmp_path / "test-bottom.jpg").exists()
        assert (tmp_path / "test-right.jpg").exists()
        assert (tmp_path / "test-top-molded.png").exists()
        assert (tmp_path / "test-left-molded.png").exists()
        assert (tmp_path / "test-bottom-molded.png").exists()
        assert (tmp_path / "test-right-molded.png").exists()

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

        # Check that final file exists
        assert (tmp_path / "test-final.png").exists()

        # Verify final image has larger dimensions than original
        from PIL import Image as PILImage
        final_img = PILImage.open(tmp_path / "test-final.png")
        assert final_img.size[0] > 100  # Width should be larger
        assert final_img.size[1] > 100  # Height should be larger
