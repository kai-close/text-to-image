"""
Text-to-Image Generator

Generate Instagram-ready images (1080x1350px) from text with elegant serif typography.

Usage:
    from text_to_image import generate_image, generate_images

    # Single image
    png_bytes = generate_image("Your text here")

    # Multiple images from long text (auto-splits at ~80-100 words)
    images = generate_images(long_text)
"""

from .generator import generate_image, generate_images

__all__ = ["generate_image", "generate_images"]
__version__ = "1.0.0"
