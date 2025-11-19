"""Command-line interface for mold_borders."""
import argparse
from border_creator.mold_borders import create_molded_borders


def parse_args(args):
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Create bordered slices and apply Particles mold effect'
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
        'particles_config',
        help='Path to the Particles config.json file'
    )
    parser.add_argument(
        'particles_path',
        help='Path to the Particles executable'
    )
    parser.add_argument(
        'output_dir',
        help='Directory where output files should be saved'
    )
    parser.add_argument(
        '--normalize-brightness',
        action='store_true',
        help='Normalize brightness of border slices before applying Particles effect. '
             'This helps ensure consistent results across borders with varying brightness.'
    )
    parser.add_argument(
        '--create-corners',
        action='store_true',
        help='Create corner pieces with dominant colors from the image. '
             'Generates 4 corner squares with colored circles that are processed with '
             'centered particle spawning, like decorative elements in classical borders.'
    )
    parser.add_argument(
        '--corner-interval',
        type=int,
        default=None,
        help='Number of generations to run for corner pieces. If not specified, '
             'the interval will be calculated based on the ratio of corner area to top slice area.'
    )
    parser.add_argument(
        '--mirror-slices',
        action='store_true',
        help='Mirror the source border slices before applying Particles effect. '
             'Top/bottom slices are mirrored horizontally, left/right slices vertically, '
             'then resized back to original dimensions before molding. '
             'This creates symmetric molded outputs.'
    )
    parser.add_argument(
        '--create-final',
        action='store_true',
        help='Create a final merged image with the original in the center surrounded '
             'by the molded borders. Uses a gap of 1/4 the border slice width.'
    )
    parser.add_argument(
        '--invert',
        action='store_true',
        help='Invert the colors in the border slices before applying Particles effect'
    )
    parser.add_argument(
        '--desaturate',
        type=float,
        default=0.0,
        help='Desaturate the border slices by the given amount (0.0 = no change, 1.0 = full grayscale) '
             'before applying Particles effect'
    )
    parser.add_argument(
        '--brightness',
        type=float,
        default=1.0,
        help='Adjust brightness of molded borders before merging into final image '
             '(0.0 = black, 1.0 = unchanged, values >1.0 = brighter). Only applies when using --create-final.'
    )
    parser.add_argument(
        '--background-color',
        default='#000000',
        help='Background color for gaps in final merged image in hex format (e.g., #000000 for black). '
             'Only applies when using --create-final. Default: #000000 (black)'
    )
    parser.add_argument(
        '--post-process-invert',
        action='store_true',
        help='Invert the molded borders and corners AFTER Particles processing, before final merge. '
             'Only applies when using --create-final. This is different from --invert which inverts '
             'BEFORE Particles processing.'
    )

    return parser.parse_args(args)


def main(args=None):
    """Main entry point for the mold_borders application."""
    # Parse arguments
    parsed_args = parse_args(args)

    # Create molded borders
    output_files = create_molded_borders(
        input_file=parsed_args.input_file,
        aspect_ratio=parsed_args.aspect_ratio,
        border_width=parsed_args.border_width,
        border_color=parsed_args.border_color,
        particles_config=parsed_args.particles_config,
        particles_path=parsed_args.particles_path,
        output_dir=parsed_args.output_dir,
        normalize_brightness_flag=parsed_args.normalize_brightness,
        create_corners_flag=parsed_args.create_corners,
        corner_interval=parsed_args.corner_interval,
        mirror_slices_flag=parsed_args.mirror_slices,
        create_final_flag=parsed_args.create_final,
        invert_flag=parsed_args.invert,
        desaturate_amount=parsed_args.desaturate,
        brightness_factor=parsed_args.brightness,
        background_color=parsed_args.background_color,
        post_process_invert_flag=parsed_args.post_process_invert
    )

    return output_files
