# Border Creator

A Python utility for creating bordered slices from the edges of images. Perfect for art projects that need to extract and enhance image borders.

## What It Does

Border Creator takes an image and:
1. Extracts slices from the four edges (top, bottom, left, right)
2. Adds a colored border around each slice on all four sides
3. Saves each bordered slice as a separate file

## Installation

This project uses `uv` for dependency management. If you don't have `uv` installed, follow the instructions at [astral.sh/uv](https://astral.sh/uv).

```bash
# Install dependencies
uv sync

# Or install in editable mode
uv pip install -e .
```

## Usage

```bash
python main.py <input_file> <aspect_ratio> <border_width> <border_color>
```

### Parameters

- **input_file**: Path to the input image (supports JPG, PNG, TIFF)
- **aspect_ratio**: Ratio in format `a:b` (e.g., `1:8`) that determines slice dimensions
- **border_width**: Width of the border to add, in pixels
- **border_color**: Hex color code (e.g., `#FF0000` for red)

### How Aspect Ratio Works

The aspect ratio determines the size of each slice:

1. **Left/Right slices**: Use the aspect ratio to calculate width: `width = image_height / ratio_denominator`
2. **Top/Bottom slices**: Use the same height as the left/right width

This ensures consistent slice dimensions across all four edges.

#### Examples:

**Example 1:** Image is 160x80 pixels, aspect ratio is `1:8`
- Left slice: 10px wide (80/8) x 80px tall
- Right slice: 10px wide x 80px tall
- Top slice: 160px wide x 10px tall (same height as left/right width)
- Bottom slice: 160px wide x 10px tall

**Example 2:** Image is 200x100 pixels, aspect ratio is `1:10`
- Left slice: 10px wide (100/10) x 100px tall
- Right slice: 10px wide x 100px tall
- Top slice: 200px wide x 10px tall (same height as left/right width)
- Bottom slice: 200px wide x 10px tall

### Usage Examples

Extract border slices from an image with 10-pixel red borders:
```bash
python main.py artwork.jpg 1:8 10 "#FF0000"
```

This creates four files:
- `artwork-top.jpg`
- `artwork-bottom.jpg`
- `artwork-left.jpg`
- `artwork-right.jpg`

Use a different aspect ratio and green borders:
```bash
python main.py photo.png 1:10 5 "#00FF00"
```

Create slices with thick blue borders:
```bash
python main.py image.tiff 1:12 20 "#0000FF"
```

## Output

For an input file named `original.jpg`, the program generates:
- `original-top.jpg`
- `original-bottom.jpg`
- `original-left.jpg`
- `original-right.jpg`

The output format matches the input format (JPG to JPG, PNG to PNG, etc.).

Each output file contains:
- The extracted edge slice from the original image
- A colored border added on all four sides

## Molded Borders (Physarum Integration)

The `mold_main.py` utility extends the border creator with physarum/slime mold effects using the Particles application. It creates border slices and then applies the Particles algorithm to each one.

### Usage

```bash
python mold_main.py <input_file> <aspect_ratio> <border_width> <border_color> \
  <particles_config> <particles_path> <output_dir>
```

### Parameters

All parameters from the basic border creator, plus:
- **particles_config**: Path to a Particles config.json file
- **particles_path**: Path to the Particles executable
- **output_dir**: Directory where all output files should be saved

### Example

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output
```

### Brightness Normalization

The `--normalize-brightness` flag can be used to normalize the brightness of each border slice before applying the Particles effect. This is especially useful when borders have varying brightness levels, as the physarum algorithm is sensitive to image brightness.

**What it does:**
- Stretches the histogram of each border slice so the brightest pixels reach near-maximum brightness (254)
- Excludes a small percentage of outlier pixels to avoid clipping
- Ensures all four borders have similar brightness characteristics for consistent Particles results

**Example with normalization:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --normalize-brightness
```

This helps prevent the slime mold algorithm from "falling apart" on darker borders while working well on brighter ones.

### Corner Pieces

The `--create-corners` flag generates decorative corner pieces inspired by classical illustrated borders (like those in Ivan Bilibin's work). These corner pieces feature dominant colors from the image and are processed with centered particle spawning.

**What it does:**
- Extracts 4 dominant colors from the image using K-means clustering
- Creates 4 square corner pieces (same size as border slice dimensions)
- Each corner has a colored circle on a black background
- Runs the Particles simulation with centered spawning (particles grow outward from the circle)
- By default, calculates the number of generations based on the ratio of corner area to top slice area
- Optionally, you can specify an exact number of generations with `--corner-interval`

**Example with corner pieces:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --create-corners
```

**Example with custom corner interval:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --create-corners \
  --corner-interval 500
```

You can combine all flags:

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --normalize-brightness \
  --create-corners \
  --corner-interval 1000
```

### Mirrored Slices

The `--mirror-slices` flag mirrors the source border slices **before** applying the Particles effect. This creates symmetric molded outputs that are perfectly mirrored.

**What it does:**
- For top/bottom slices: mirrors horizontally (left-right), creating a pattern like `A|A'` where `A'` is the mirror image
- For left/right slices: mirrors vertically (top-bottom)
- The mirrored slice is resized back to original dimensions before adding borders and running Particles
- The resulting molded output has symmetric particle growth patterns

**Example with mirrored slices:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --mirror-slices
```

You can combine mirroring with all other flags:

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --normalize-brightness \
  --create-corners \
  --corner-interval 1000 \
  --mirror-slices
```

### Final Merged Image

The `--create-final` flag creates a final composite image with the original in the center surrounded by the molded borders.

**What it does:**
- Merges the 4 molded border slices around the original image
- If `--create-corners` is also used, includes the 4 molded corner pieces aligned with the borders
- Uses a gap of 1/4 the border slice width between borders and the original
- Creates a black background in the gaps
- Saves as `{filename}-final.png`

**Example with final merged image:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --create-final
```

**Complete example with all flags:**

```bash
python mold_main.py artwork.jpg 1:8 10 "#FF0000" \
  ~/src/Particles/config.json \
  ~/Library/Developer/Xcode/DerivedData/Particles-*/Build/Products/Debug/Particles.app/Contents/MacOS/Particles \
  ./output \
  --normalize-brightness \
  --mirror-slices \
  --create-corners \
  --corner-interval 1000 \
  --create-final
```

### Output

The number and types of output files depend on which flags are used:

**Basic output (no flags)** - 8 files:
- 4 border files: `artwork-{position}.jpg`
- 4 molded files: `artwork-{position}-molded.png`

**With `--create-final`** - 9 files:
- 4 border files
- 4 molded files
- 1 final merged image: `artwork-final.png`

**With `--mirror-slices`** - 8 files:
- 4 border files (from mirrored source slices)
- 4 molded files (with symmetric patterns)

**With `--create-corners`** - 16 files:
- 4 border files
- 4 molded files
- 4 corner base files: `artwork-{corner}.png`
- 4 molded corner files: `artwork-{corner}-molded.png`

**With all flags** - 17 files:
- 4 border files (from mirrored source slices)
- 4 molded files (with symmetric patterns)
- 4 corner base files
- 4 molded corner files
- 1 final merged image

**Border files (same format as input):**
- `artwork-top.jpg`
- `artwork-bottom.jpg`
- `artwork-left.jpg`
- `artwork-right.jpg`

**Molded files (PNG format from Particles):**
- `artwork-top-molded.png`
- `artwork-bottom-molded.png`
- `artwork-left-molded.png`
- `artwork-right-molded.png`

Note: When using `--mirror-slices`, the border and molded files contain mirrored/symmetric content, but have the same filenames.

With `--create-corners`, you'll also get 8 additional corner files:

**Corner base files (PNG with colored circles):**
- `artwork-top-left.png`
- `artwork-top-right.png`
- `artwork-bottom-left.png`
- `artwork-bottom-right.png`

**Molded corner files (PNG from Particles with centered spawning):**
- `artwork-top-left-molded.png`
- `artwork-top-right-molded.png`
- `artwork-bottom-left-molded.png`
- `artwork-bottom-right-molded.png`

The molded files are created by running the Particles physarum simulation on each border file and corner piece.

## Development

### Running Tests

The project has comprehensive test coverage with 59 tests covering unit, integration, and end-to-end scenarios:

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run specific test file
uv run pytest tests/test_image_processing.py
```

### Project Structure

```
border-creator/
├── border_creator/
│   ├── __init__.py
│   ├── cli.py                 # Command-line interface
│   ├── image_processing.py    # Image slicing and border logic
│   ├── file_operations.py     # File saving operations
│   ├── mold_borders.py        # Molded borders core logic
│   └── mold_borders_cli.py    # Molded borders CLI
├── tests/
│   ├── test_cli.py
│   ├── test_image_processing.py
│   ├── test_file_operations.py
│   ├── test_integration.py
│   ├── test_end_to_end.py
│   ├── test_brightness_normalization.py
│   ├── test_corner_pieces.py
│   ├── test_mirroring.py
│   ├── test_merge_borders.py
│   ├── test_mold_borders.py
│   ├── test_mold_cli.py
│   └── test_mold_end_to_end.py
├── main.py                     # Entry point for basic border creator
├── mold_main.py                # Entry point for molded borders
└── pyproject.toml
```

## Requirements

- Python >= 3.11
- Pillow (PIL) for image processing
- NumPy for brightness normalization and image processing
- scikit-learn for K-means color clustering
- pytest for testing

## License

This project is provided as-is for art and creative projects.
