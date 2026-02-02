# Text-to-Image

Generate Instagram-ready images (1080x1350px) from text with elegant serif typography.

## Installation

```bash
pip install git+https://github.com/kai-close/text-to-image.git
```

## Usage

```python
from text_to_image import generate_image, generate_images
from pathlib import Path

# Generate a single image
png_bytes = generate_image("Your text here...")
Path("output.png").write_bytes(png_bytes)

# Generate multiple images from long text
# (auto-splits at sentence boundaries, ~80-100 words per image)
images = generate_images(long_text)
for i, img in enumerate(images):
    Path(f"page_{i:02d}.png").write_bytes(img)
```

## Output Specs

- **Dimensions**: 1080x1350px (Instagram 4:5 portrait)
- **Background**: Pure black (#000000)
- **Text**: Off-white (#F5F5F5)
- **Font**: Cormorant Garamond (serif, 42pt)
- **Margins**: Safe areas for Instagram UI elements

## Custom Font

```python
from text_to_image import generate_image
from text_to_image.generator import set_font_path

set_font_path("/path/to/your/font.ttf")
png = generate_image("Using custom font")
```

## License

MIT
