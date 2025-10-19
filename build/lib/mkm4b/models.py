"""Domain models for audiobook conversion."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class AudioBookMetadata:
    """Metadata for an audiobook."""

    title: Optional[str] = None
    author: Optional[str] = None

    def has_metadata(self) -> bool:
        """Check if any metadata is present."""
        return self.title is not None or self.author is not None


@dataclass(frozen=True)
class CoverImage:
    """Cover image for an audiobook."""

    path: Path
    is_temp: bool = False

    def __post_init__(self):
        """Validate the cover image path."""
        if not self.path.exists():
            raise FileNotFoundError(f"Cover image not found: {self.path}")

        if not self.path.is_file():
            raise ValueError(f"Cover image path is not a file: {self.path}")

    @property
    def absolute_path(self) -> Path:
        """Get absolute path to the image."""
        return self.path.absolute()

    def cleanup(self) -> None:
        """Clean up temporary file if applicable."""
        if self.is_temp:
            try:
                self.path.unlink()
            except OSError:
                pass  # Best effort cleanup


@dataclass(frozen=True)
class AudioFile:
    """Represents a single audio file."""

    path: Path

    def __post_init__(self):
        """Validate the audio file path."""
        if not self.path.exists():
            raise FileNotFoundError(f"Audio file not found: {self.path}")

        if not self.path.is_file():
            raise ValueError(f"Audio file path is not a file: {self.path}")

    @property
    def absolute_path(self) -> Path:
        """Get absolute path to the audio file."""
        return self.path.absolute()

    @property
    def name(self) -> str:
        """Get file name."""
        return self.path.name


@dataclass(frozen=True)
class ConversionRequest:
    """Request to convert audio files to M4B format."""

    audio_files: list[AudioFile]
    output_path: Path
    metadata: AudioBookMetadata
    cover: Optional[CoverImage] = None

    def __post_init__(self):
        """Validate the conversion request."""
        if not self.audio_files:
            raise ValueError("At least one audio file is required for conversion")

        if self.output_path.exists() and not self.output_path.is_file():
            raise ValueError(f"Output path exists and is not a file: {self.output_path}")
