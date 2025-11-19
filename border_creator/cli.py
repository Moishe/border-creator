"""Command-line interface for border-creator."""
import argparse
from PIL import Image
from border_creator.image_processing import extract_slices, add_border, invert_image, desaturate_image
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
    parser.add_argument(
        '--invert',
        action='store_true',
        help='Invert the colors in the border slices'
    )
    parser.add_argument(
        '--desaturate',
        type=float,
        default=0.0,
        help='Desaturate the border slices by the given amount (0.0 = no change, 1.0 = full grayscale)'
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

    # Apply transformations to slices
    transformed_slices = {}
    for position, slice_img in slices.items():
        transformed = slice_img

        # Apply desaturation if requested
        if parsed_args.desaturate > 0.0:
            transformed = desaturate_image(transformed, parsed_args.desaturate)

        # Apply inversion if requested
        if parsed_args.invert:
            transformed = invert_image(transformed)

        transformed_slices[position] = transformed

    # Add borders to each slice
    bordered_slices = {}
    for position, slice_img in transformed_slices.items():
        bordered_slices[position] = add_border(
            slice_img,
            parsed_args.border_width,
            parsed_args.border_color
        )

    # Save the bordered slices
    output_files = save_slices(bordered_slices, parsed_args.input_file)

    return output_files
