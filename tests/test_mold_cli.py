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

    def test_invert_flag(self):
        """Test that --invert flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--invert"
        ])

        assert args.invert is True

    def test_invert_default_false(self):
        """Test that invert defaults to False when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.invert is False

    def test_desaturate_flag(self):
        """Test that --desaturate flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--desaturate", "0.5"
        ])

        assert args.desaturate == 0.5

    def test_desaturate_default_zero(self):
        """Test that desaturate defaults to 0.0 when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.desaturate == 0.0

    def test_both_invert_and_desaturate(self):
        """Test that both --invert and --desaturate can be used together."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--invert",
            "--desaturate", "0.75"
        ])

        assert args.invert is True
        assert args.desaturate == 0.75

    def test_brightness_flag(self):
        """Test that --brightness flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--brightness", "0.7"
        ])

        assert args.brightness == 0.7

    def test_brightness_default_one(self):
        """Test that brightness defaults to 1.0 when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.brightness == 1.0

    def test_background_color_flag(self):
        """Test that --background-color flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--background-color", "#FF00FF"
        ])

        assert args.background_color == "#FF00FF"

    def test_background_color_default_black(self):
        """Test that background-color defaults to black when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.background_color == "#000000"

    def test_post_process_invert_flag(self):
        """Test that --post-process-invert flag is parsed correctly."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir",
            "--post-process-invert"
        ])

        assert args.post_process_invert is True

    def test_post_process_invert_default_false(self):
        """Test that post-process-invert defaults to False when not provided."""
        args = parse_args([
            "input.jpg",
            "1:8",
            "10",
            "#FF0000",
            "/path/to/config.json",
            "~/Library/Developer/Xcode/DerivedData/Particles-gpxaztcctshpydccgdjgropiynll/Build/Products/Debug/Particles.app/Contents/MacOS/Particles",
            "/output/dir"
        ])

        assert args.post_process_invert is False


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

        # Check that files exist in working/ subdirectory
        working_dir = tmp_path / "working"
        assert (working_dir / "test-top.jpg").exists()
        assert (working_dir / "test-left.jpg").exists()
        assert (working_dir / "test-bottom.jpg").exists()
        assert (working_dir / "test-right.jpg").exists()
