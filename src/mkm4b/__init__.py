"""mkm4b - Convert audio files to M4B audiobook format.

A fast, clean command-line utility for creating audiobooks.
"""

__version__ = "0.1.0"

from .cli import main
from .constants import SUPPORTED_AUDIO_FORMATS, SUPPORTED_IMAGE_FORMATS
from .converter import FFmpegConverter
from .exceptions import (
    ConversionError,
    FFmpegNotFoundError,
    MkmException,
    UnsupportedFormatError,
)
from .finder import AudioFileFinder, CoverImageValidator
from .models import AudioBookMetadata, AudioFile, ConversionRequest, CoverImage

__all__ = [
    # Main entry point
    "main",
    # Version
    "__version__",
    # Models
    "AudioBookMetadata",
    "AudioFile",
    "ConversionRequest",
    "CoverImage",
    # Services
    "FFmpegConverter",
    "AudioFileFinder",
    "CoverImageValidator",
    # Exceptions
    "MkmException",
    "FFmpegNotFoundError",
    "ConversionError",
    "UnsupportedFormatError",
    # Constants
    "SUPPORTED_AUDIO_FORMATS",
    "SUPPORTED_IMAGE_FORMATS",
]
