"""Command-line interface for border-creator."""
import argparse
from PIL import Image
from border_creator.image_processing import extract_slices, add_border
from border_creator.file_operations import save_slices


def parse_args(args):
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Create bordered slices from image edges'
    )
    parser.add_argument(
        'input_file',
        help='Path to the input image file (JPG, PNG, or TIFF)'
    )
    parser.add_argument(
        'aspect_ratio',
        help='Aspect ratio for slices (e.g., 1:8)'
    )
    parser.add_argument(
        'border_width',
        type=int,
        help='Width of the border to add in pixels'
    )
    parser.add_argument(
        'border_color',
        help='Color of the border in hex format (e.g., #FF0000)'
    )

    return parser.parse_args(args)


def main(args=None):
    """Main entry point for the border-creator application."""
    # Parse arguments
    parsed_args = parse_args(args)

    # Load the input image
    image = Image.open(parsed_args.input_file)

    # Extract border slices
    slices = extract_slices(image, parsed_args.aspect_ratio)

    # Add borders to each slice
    bordered_slices = {}
    for position, slice_img in slices.items():
        bordered_slices[position] = add_border(
            slice_img,
            parsed_args.border_width,
            parsed_args.border_color
        )

    # Save the bordered slices
    output_files = save_slices(bordered_slices, parsed_args.input_file)

    return output_files
