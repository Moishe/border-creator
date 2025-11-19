"""Core logic for creating molded borders using the Particles application."""
import os
import subprocess
import json
from pathlib import Path
from PIL import Image
from border_creator.image_processing import (
    extract_slices, add_border, normalize_brightness,
    extract_dominant_colors, create_corner_piece, create_mirrored_image,
    merge_borders_with_image, invert_image, desaturate_image, adjust_brightness
)
from border_creator.file_operations import save_slices


def create_molded_borders(
    input_file,
    aspect_ratio,
    border_width,
    border_color,
    particles_config,
    particles_path,
    output_dir,
    normalize_brightness_flag=False,
    create_corners_flag=False,
    corner_interval=None,
    mirror_slices_flag=False,
    create_final_flag=False,
    invert_flag=False,
    desaturate_amount=0.0,
    brightness_factor=1.0,
    background_color='#000000',
    post_process_invert_flag=False
):
    """
    Create border slices and apply Particles mold effect to each.

    Args:
        input_file: Path to the input image file
        aspect_ratio: Aspect ratio for slices (e.g., "1:8")
        border_width: Width of the border in pixels
        border_color: Hex color code for the border (e.g., "#FF0000")
        particles_config: Path to the Particles config.json file
        particles_path: Path to the Particles executable
        output_dir: Directory where output files should be saved
        normalize_brightness_flag: If True, normalize brightness of each border
                                   slice to ensure consistent Particles results
        create_corners_flag: If True, create corner pieces with dominant colors
        corner_interval: If provided, use this interval for corner pieces. If None,
                        calculate based on area ratio to top slice
        mirror_slices_flag: If True, mirror source slices before molding for symmetric output
        create_final_flag: If True, create final merged image with borders around original
        invert_flag: If True, invert colors in border slices before applying Particles effect
        desaturate_amount: Amount to desaturate border slices (0.0-1.0) before applying Particles effect
        brightness_factor: Brightness multiplier for molded borders before final merge (0.0-1.0+, default 1.0)
        background_color: Hex color string for background in final merged image (e.g., "#000000"), default black
        post_process_invert_flag: If True, invert molded borders and corners AFTER Particles processing,
                                  before final merge. Only applies when create_final_flag=True.

    Returns:
        List of all created file paths (border files + molded files + corner files + final)
    """
    # Verify particles config exists
    if not os.path.exists(particles_config):
        raise FileNotFoundError(f"Particles config file not found: {particles_config}")

    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Create working subdirectory for intermediate files
    working_path = output_path / "working"
    working_path.mkdir(parents=True, exist_ok=True)

    # Step 1: Load the input image
    image = Image.open(input_file)

    # Step 2: Extract border slices
    slices = extract_slices(image, aspect_ratio)

    # Step 3: Mirror slices if requested (before brightness normalization and bordering)
    if mirror_slices_flag:
        mirrored_slices = {}
        for position, slice_img in slices.items():
            mirrored_slices[position] = create_mirrored_image(slice_img, position)
        slices = mirrored_slices

    # Step 4: Normalize brightness if requested
    if normalize_brightness_flag:
        normalized_slices = {}
        for position, slice_img in slices.items():
            normalized_slices[position] = normalize_brightness(slice_img)
        slices = normalized_slices

    # Step 4.5: Apply color transformations if requested (desaturate and/or invert)
    if desaturate_amount > 0.0 or invert_flag:
        transformed_slices = {}
        for position, slice_img in slices.items():
            transformed = slice_img

            # Apply desaturation if requested
            if desaturate_amount > 0.0:
                transformed = desaturate_image(transformed, desaturate_amount)

            # Apply inversion if requested
            if invert_flag:
                transformed = invert_image(transformed)

            transformed_slices[position] = transformed
        slices = transformed_slices

    # Step 5: Add borders to each slice
    bordered_slices = {}
    for position, slice_img in slices.items():
        bordered_slices[position] = add_border(
            slice_img,
            border_width,
            border_color
        )

    # Step 4: Save the bordered slices to the working directory
    input_basename = os.path.basename(input_file)
    input_name, input_ext = os.path.splitext(input_basename)

    border_files = []
    for position, bordered_img in bordered_slices.items():
        output_filename = f"{input_name}-{position}{input_ext}"
        output_filepath = working_path / output_filename
        bordered_img.save(output_filepath)
        border_files.append(str(output_filepath))

    # Step 5: Run Particles on each border file to create molded versions
    molded_files = []
    particles_path_expanded = os.path.expanduser(particles_path)

    for border_file in border_files:
        # Run Particles application (saves to working directory)
        molded_file = _run_particles(
            border_file,
            particles_config,
            particles_path_expanded,
            str(working_path)
        )
        if molded_file:
            molded_files.append(molded_file)

    # Step 6: Create corner pieces if requested
    corner_files = []
    if create_corners_flag:
        # Extract dominant colors from the original image
        dominant_colors = extract_dominant_colors(image, n_colors=4)

        # Calculate corner piece size (use the border slice dimension)
        corner_size = slices['top'].size[1]  # Height of top slice = width of left/right

        # Determine the interval for corner pieces
        if corner_interval is None:
            # Calculate area ratio to adjust interval
            # Corner area = corner_size^2
            # Top slice area = top_width * top_height
            top_slice = slices['top']
            top_area = top_slice.size[0] * top_slice.size[1]
            corner_area = corner_size * corner_size
            area_ratio = corner_area / top_area

            # Read the config to get the original interval
            with open(particles_config, 'r') as f:
                config_text = f.read()
                import re
                config_text = re.sub(r',(\s*[}\]])', r'\1', config_text)
                config = json.loads(config_text)
                original_interval = config.get('output', {}).get('interval', 1)

            # Calculate scaled interval for corners
            corner_interval = int(original_interval * area_ratio)

        # Create and save corner pieces
        corner_names = ['top-left', 'top-right', 'bottom-left', 'bottom-right']
        for i, corner_name in enumerate(corner_names):
            # Create corner piece with dominant color
            corner_img = create_corner_piece(corner_size, dominant_colors[i])

            # Apply brightness normalization if requested
            if normalize_brightness_flag:
                corner_img = normalize_brightness(corner_img)

            # Apply color transformations if requested (desaturate and/or invert)
            if desaturate_amount > 0.0:
                corner_img = desaturate_image(corner_img, desaturate_amount)

            if invert_flag:
                corner_img = invert_image(corner_img)

            # Save corner piece to working directory
            corner_filename = f"{input_name}-{corner_name}.png"
            corner_filepath = working_path / corner_filename
            corner_img.save(corner_filepath)
            corner_files.append(str(corner_filepath))

            # Run Particles on corner piece with centered spawning and scaled interval
            molded_corner = _run_particles(
                str(corner_filepath),
                particles_config,
                particles_path_expanded,
                str(working_path),
                center_spawn=True,
                interval_override=corner_interval
            )
            if molded_corner:
                corner_files.append(molded_corner)

    # Step 7: Create final merged image if requested
    final_file = []
    if create_final_flag:
        # Load molded border images
        molded_borders = {}
        for molded_file in molded_files:
            # Determine position from filename
            molded_path = Path(molded_file)
            filename = molded_path.stem  # e.g., "artwork-top-molded"
            parts = filename.split('-')
            if len(parts) >= 2:
                position = parts[-2]  # Second to last part is position
                border_img = Image.open(molded_file)

                # Apply brightness adjustment if requested
                if brightness_factor != 1.0:
                    border_img = adjust_brightness(border_img, brightness_factor)

                # Apply post-process inversion if requested
                if post_process_invert_flag:
                    border_img = invert_image(border_img)

                molded_borders[position] = border_img

        # Load molded corner images if they exist
        molded_corners = {}
        for corner_file in corner_files:
            if '-molded.png' in corner_file:
                corner_path = Path(corner_file)
                filename = corner_path.stem  # e.g., "artwork-top-left-molded"
                # Extract corner position (e.g., "top-left")
                # Format is: {name}-{corner_position}-molded
                parts = filename.split('-')
                if len(parts) >= 3:
                    # Last part is "molded", second to last and third to last form corner position
                    corner_position = f"{parts[-3]}-{parts[-2]}"  # e.g., "top-left"
                    corner_img = Image.open(corner_file)

                    # Apply brightness adjustment if requested
                    if brightness_factor != 1.0:
                        corner_img = adjust_brightness(corner_img, brightness_factor)

                    # Apply post-process inversion if requested
                    if post_process_invert_flag:
                        corner_img = invert_image(corner_img)

                    molded_corners[corner_position] = corner_img

        # Only create final if we have all 4 borders
        if len(molded_borders) == 4:
            # Convert hex background color to RGB tuple
            hex_color = background_color.lstrip('#')
            rgb_background = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

            # Merge borders with original image, including corners if available
            final_image = merge_borders_with_image(
                image,
                molded_borders,
                corners=molded_corners if molded_corners else None,
                background_color=rgb_background
            )

            # Save final image
            final_filename = f"{input_name}-final.png"
            final_filepath = output_path / final_filename
            final_image.save(final_filepath)
            final_file.append(str(final_filepath))

    # Return all created files
    return border_files + molded_files + corner_files + final_file


def _run_particles(input_file, config_file, particles_path, output_dir, center_spawn=False, interval_override=None):
    """
    Run the Particles application on a single file.

    Args:
        input_file: Path to the input image file
        config_file: Path to the Particles config file
        particles_path: Path to the Particles executable
        output_dir: Directory where output should be saved
        center_spawn: If True, override config to spawn particles from center
        interval_override: If provided, override the output.interval value

    Returns:
        Path to the molded output file, or None if creation failed
    """
    # Read the config file (handle trailing commas by removing them)
    with open(config_file, 'r') as f:
        config_text = f.read()
        # Remove trailing commas before closing braces/brackets
        import re
        config_text = re.sub(r',(\s*[}\]])', r'\1', config_text)
        config = json.loads(config_text)

    # Get the base filename for output
    input_basename = os.path.basename(input_file)
    input_name, input_ext = os.path.splitext(input_basename)

    # Construct the Particles command
    cmd = [
        particles_path,
        '--config', config_file,
        '--texturePath', input_file,
        '--output.path', output_dir
    ]

    # If center spawn is requested, add config overrides for centered spawning
    if center_spawn:
        cmd.extend([
            '--set', 'colonies.dense.seed_filters.location.distributed=false',
            '--set', 'colonies.dense.seed_filters.location.ratio.x=0.5',
            '--set', 'colonies.dense.seed_filters.location.ratio.y=0.5'
        ])

    # If interval override is provided, override the output.interval value
    if interval_override is not None:
        cmd.extend([
            '--set', f'output.interval={int(interval_override)}'
        ])

    # Run the Particles application
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"Warning: Particles failed for {input_file}: {e.stderr}")
        return None

    # Find the molded output file
    # The Particles app creates files with a pattern like: {timestamp}-{counter}-main.png
    output_path = Path(output_dir)

    # Look for the main output file from Particles (always ends with -main.png)
    # Find the most recently created -main.png file
    main_files = list(output_path.glob("*-main.png"))
    main_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    if main_files:
        # Rename the Particles output to our desired format
        molded_filename = f"{input_name}-molded.png"
        molded_filepath = output_path / molded_filename

        # Rename the Particles output
        main_files[0].rename(molded_filepath)
        return str(molded_filepath)

    return None
