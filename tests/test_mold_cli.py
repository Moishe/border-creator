"""CLI tests for mold_borders_cli module."""
import pytest
import json
import shutil
import re
from pathlib import Path
from PIL import Image
from border_creator.mold_borders_cli import parse_args, main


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


class TestParseArgs:
    """Test argument parsing for mold borders CLI."""

    def test_parses_all_required_arguments(self):
        """Test that all required arguments are parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.input_file == "input.jpg"
        assert args.aspect_ratio == "1:8"
        assert args.border_width == 10
        assert args.border_color == "#FF0000"
        assert args.particles_config == "/path/to/config.json"
        assert args.particles_path == "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles"
        assert args.output_dir == "/output/dir"

    def test_border_width_is_integer(self):
        """Test that border_width is parsed as integer."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "15",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert isinstance(args.border_width, int)
        assert args.border_width == 15

    def test_corner_interval_flag(self):
        """Test that --corner-interval flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--corner-interval", "500"
        ])

        assert args.corner_interval == 500

    def test_corner_interval_default_none(self):
        """Test that corner_interval defaults to None when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.corner_interval is None


class TestMain:
    """Test main function for mold borders CLI."""

    def test_creates_output_files(self, tmp_path):
        """Test that main creates all expected output files."""
        # Create a test image
        test_image = tmp_path / "test.jpg"
        img = Image.new('RGB', (100, 100), color='red')
        img.save(test_image)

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

        # Should return 8 files
        assert len(output_files) == 8

        # Check that files exist
        assert (tmp_path / "test-top.jpg").exists()
        assert (tmp_path / "test-left.jpg").exists()
        assert (tmp_path / "test-bottom.jpg").exists()
        assert (tmp_path / "test-right.jpg").exists()
