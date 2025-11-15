import pytest
from border_creator.cli import parse_args


def test_parse_args_with_valid_inputs():
    """Test that parse_args correctly parses valid command-line arguments."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000"
    ])

    assert args.input_file == "input.jpg"
    assert args.aspect_ratio == "1:8"
    assert args.border_width == 10
    assert args.border_color == "#FF0000"


def test_parse_args_missing_arguments():
    """Test that parse_args raises error when arguments are missing."""
    with pytest.raises(SystemExit):
        parse_args(["input.jpg", "1:8"])
