"""End-to-end tests for mold borders utility."""
import pytest
import json
import shutil
import re
from pathlib import Path
from PIL import Image
from border_creator.mold_borders_cli import main


PARTICLES_CONFIG_SOURCE = "/Users/moishe/src/Particles/config.json"


def create_fast_test_config(tmp_path):
    """Create a test config with fast settings (interval=1, count=1)."""
    config_file = tmp_path / "particles_config.json"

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


class TestMoldBordersEndToEnd:
    """End-to-end tests for the complete mold borders workflow."""

    def test_complete_workflow(self, tmp_path):
        """Test the complete workflow from input image to molded borders."""
        # Create a test image with some color variation
        test_image = tmp_path / "artwork.jpg"
        img = Image.new('RGB', (200, 100), color='blue')
        img.save(test_image)

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        # Create output directory
        output_dir = tmp_path / "output"

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        # Run the complete workflow
        output_files = main([
            str(test_image),
            "1:10",
            "5",
            "#00FF00",
            str(config_file),
            particles_path,
            str(output_dir)
        ])

        # Verify all 8 files were created
        assert len(output_files) == 8

        # Verify border files exist in working/ subdirectory and are valid images
        working_dir = output_dir / "working"
        for position in ['top', 'left', 'bottom', 'right']:
            border_file = working_dir / f"artwork-{position}.jpg"
            assert border_file.exists()
            # Verify it's a valid image
            with Image.open(border_file) as img:
                assert img.size[0] > 0
                assert img.size[1] > 0

        # Verify molded files are in the output list (Particles outputs PNG)
        molded_files = [f for f in output_files if '-molded.png' in f]
        assert len(molded_files) == 4

    def test_preserves_image_format(self, tmp_path):
        """Test that output format matches input format."""
        # Create a PNG test image
        test_image = tmp_path / "test.png"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image, format='PNG')

        # Create fast test config
        config_file = create_fast_test_config(tmp_path)

        particles_path = "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"

        output_files = main([
            str(test_image),
            "1:8",
            "10",
            "#FF0000",
            str(config_file),
            particles_path,
            str(tmp_path)
        ])

        # Check that border files have PNG extension in working/ subdirectory
        working_dir = tmp_path / "working"
        assert (working_dir / "test-top.png").exists()
        assert (working_dir / "test-left.png").exists()
        assert (working_dir / "test-bottom.png").exists()
        assert (working_dir / "test-right.png").exists()
