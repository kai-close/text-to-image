"""
Core image generation module.

Creates 1080x1350px Instagram-ready images with:
- Black background
- Off-white (#F5F5F5) centered text
- Cormorant Garamond serif font
- Pixel-accurate text wrapping
- Vertical centering within safe margins
"""

import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Image dimensions (Instagram 4:5 portrait)
IMAGE_WIDTH = 1080
IMAGE_HEIGHT = 1350

# Colors
BACKGROUND_COLOR = (0, 0, 0)  # Pure black
TEXT_COLOR = "#F5F5F5"  # Off-white

# Typography
FONT_SIZE = 42
LINE_HEIGHT_MULTIPLIER = 1.7

# Margins (Instagram safe areas)
MARGIN_TOP = 100
MARGIN_BOTTOM = 150
MARGIN_SIDES = 80

# Font resolution order:
# 1. Package data (installed via pip)
# 2. Assets folder (development)
# 3. Custom path via set_font_path()
_FONT_PATHS = [
    Path(sys.prefix) / "share" / "text_to_image" / "fonts" / "CormorantGaramond-Regular.ttf",
    Path(__file__).parent.parent.parent / "assets" / "fonts" / "CormorantGaramond-Regular.ttf",
]
_custom_font_path: Path | None = None


def set_font_path(path: str | Path) -> None:
    """Set a custom font path (TTF file)."""
    global _custom_font_path
    _custom_font_path = Path(path)


def _get_font_path() -> Path:
    """Resolve font path from available locations."""
    if _custom_font_path and _custom_font_path.exists():
        return _custom_font_path

    for path in _FONT_PATHS:
        if path.exists():
            return path

    raise FileNotFoundError(
        "Font file not found. Either:\n"
        "  1. Install the package properly (pip install text-to-image)\n"
        "  2. Place CormorantGaramond-Regular.ttf in assets/fonts/\n"
        "  3. Call set_font_path('/path/to/your/font.ttf')"
    )


def _get_font(size: int = FONT_SIZE) -> ImageFont.FreeTypeFont:
    """Load the font at specified size."""
    return ImageFont.truetype(str(_get_font_path()), size)


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> str:
    """Wrap text to fit within pixel width using word boundaries."""
    words = text.split()
    lines: list[str] = []
    current_line: list[str] = []

    for word in words:
        # Handle very long words
        if font.getlength(word) > max_width:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = []
            # Break long word character by character
            segment = ""
            for char in word:
                if font.getlength(segment + char) <= max_width:
                    segment += char
                else:
                    if segment:
                        lines.append(segment)
                    segment = char
            if segment:
                current_line = [segment]
            continue

        test_line = " ".join(current_line + [word])
        if font.getlength(test_line) <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    return "\n".join(lines)


def _split_into_blocks(text: str, min_words: int = 80, max_words: int = 100) -> list[str]:
    """Split text into blocks at sentence boundaries."""
    text = text.strip()
    if not text:
        return [text]

    # Split at sentence endings
    sentences = re.split(r'(?:(?<=[.!?]")|(?<=[.!?]))\s+', text)
    sentences = [s for s in sentences if s.strip()]

    if not sentences:
        return [text]

    blocks: list[str] = []
    current_sentences: list[str] = []
    current_word_count = 0

    for sentence in sentences:
        sentence_words = len(sentence.split())

        if current_word_count + sentence_words > max_words and current_sentences:
            blocks.append(" ".join(current_sentences))
            current_sentences = [sentence]
            current_word_count = sentence_words
        else:
            current_sentences.append(sentence)
            current_word_count += sentence_words

    if current_sentences:
        blocks.append(" ".join(current_sentences))

    return blocks


def generate_image(text: str) -> bytes:
    """
    Generate an Instagram-ready image with the given text.

    Args:
        text: The text to render on the image

    Returns:
        PNG image as bytes

    Raises:
        ValueError: If text is empty
        FileNotFoundError: If font file is not found
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    font = _get_font()
    text_area_width = IMAGE_WIDTH - (2 * MARGIN_SIDES)
    wrapped_text = _wrap_text(text.strip(), font, text_area_width)

    # Create image
    img = Image.new("RGB", (IMAGE_WIDTH, IMAGE_HEIGHT), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)

    # Calculate spacing
    spacing = int(FONT_SIZE * (LINE_HEIGHT_MULTIPLIER - 1))

    # Calculate text height for vertical centering
    text_bbox = draw.multiline_textbbox(
        (0, 0), wrapped_text, font=font, spacing=spacing, align="center"
    )
    text_height = text_bbox[3] - text_bbox[1]

    # Vertical centering within safe area
    available_height = IMAGE_HEIGHT - MARGIN_TOP - MARGIN_BOTTOM
    y_position = MARGIN_TOP + (available_height - text_height) // 2

    # Draw centered text
    draw.multiline_text(
        (IMAGE_WIDTH // 2, y_position),
        wrapped_text,
        font=font,
        fill=TEXT_COLOR,
        spacing=spacing,
        align="center",
        anchor="ma",
    )

    # Export as PNG
    buffer = BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def generate_images(text: str, min_words: int = 80, max_words: int = 100) -> list[bytes]:
    """
    Generate multiple images from long text.

    Automatically splits text at sentence boundaries into ~80-100 word blocks.

    Args:
        text: Full text to render
        min_words: Target minimum words per block
        max_words: Maximum words before starting new block

    Returns:
        List of PNG images as bytes (always at least one)
    """
    blocks = _split_into_blocks(text, min_words, max_words)
    return [generate_image(block) for block in blocks]
