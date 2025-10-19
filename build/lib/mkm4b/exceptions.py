"""Custom exceptions for mkm4b."""


class MkmException(Exception):
    """Base exception for mkm4b errors."""
    pass


class FFmpegNotFoundError(MkmException):
    """Raised when FFmpeg is not available."""
    pass


class ConversionError(MkmException):
    """Raised when audio conversion fails."""
    pass


class UnsupportedFormatError(MkmException):
    """Raised when an unsupported file format is encountered."""
    pass
