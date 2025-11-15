"""File operations for border-creator."""
import os


def generate_output_filename(input_filename, position):
    """Generate output filename for a slice.

    Args:
        input_filename: Original input filename (with or without path)
        position: Position of the slice ('top', 'bottom', 'left', 'right')

    Returns:
        Output filename with position inserted before the extension
    """
    # Split the filename into base and extension
    base, ext = os.path.splitext(input_filename)

    # Create the new filename with position
    return f"{base}-{position}{ext}"


def save_slices(slices, input_filename):
    """Save all slices to files.

    Args:
        slices: Dictionary of slices with keys 'top', 'bottom', 'left', 'right'
        input_filename: Original input filename (used to generate output filenames)

    Returns:
        List of output filenames that were created
    """
    output_files = []

    for position, image in slices.items():
        output_filename = generate_output_filename(input_filename, position)
        image.save(output_filename)
        output_files.append(output_filename)

    return output_files
