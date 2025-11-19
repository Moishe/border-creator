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


def test_parse_args_with_invert_flag():
    """Test that parse_args correctly handles the --invert flag."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000",
        "--invert"
    ])

    assert args.invert is True


def test_parse_args_without_invert_flag():
    """Test that invert defaults to False when flag is not provided."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000"
    ])

    assert args.invert is False


def test_parse_args_with_desaturate_flag():
    """Test that parse_args correctly handles the --desaturate flag."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000",
        "--desaturate", "0.5"
    ])

    assert args.desaturate == 0.5


def test_parse_args_without_desaturate_flag():
    """Test that desaturate defaults to 0.0 when flag is not provided."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000"
    ])

    assert args.desaturate == 0.0


def test_parse_args_with_both_flags():
    """Test that both --invert and --desaturate can be used together."""
    args = parse_args([
        "input.jpg",
        "1:8",
        "10",
        "#FF0000",
        "--invert",
        "--desaturate", "0.75"
    ])

    assert args.invert is True
    assert args.desaturate == 0.75
