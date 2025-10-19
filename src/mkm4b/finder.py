"""File finding services for audio files and cover images."""

import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

from .constants import SUPPORTED_AUDIO_FORMATS, SUPPORTED_IMAGE_FORMATS
from .exceptions import UnsupportedFormatError
from .models import AudioFile, CoverImage


class OutputWriter(Protocol):
    """Protocol for writing output messages."""

    def write(self, message: str) -> None:
        """Write a message."""
        ...


class AudioFileFinder:
    """Finds and validates audio files."""

    def __init__(self, output_writer: OutputWriter):
        """Initialize the finder.

        Args:
            output_writer: Writer for warning and info messages
        """
        self._output = output_writer

    def find_audio_files(self, paths: list[str]) -> list[AudioFile]:
        """Find all audio files from given paths.

        Args:
            paths: List of file or directory paths

        Returns:
            List of AudioFile objects, sorted by name

        Raises:
            FileNotFoundError: If a path doesn't exist
            UnsupportedFormatError: If a file has an unsupported format
        """
        audio_files = []

        for path_str in paths:
            path = Path(path_str)

            if not path.exists():
                self._output.write(f"Warning: Path does not exist: {path}")
                continue

            if path.is_file():
                audio_files.extend(self._process_file(path))
            elif path.is_dir():
                audio_files.extend(self._process_directory(path))

        # Remove duplicates and sort by name
        unique_files = list(set(audio_files))
        return sorted(unique_files, key=lambda f: f.name)

    def _process_file(self, path: Path) -> list[AudioFile]:
        """Process a single file path.

        Args:
            path: Path to the file

        Returns:
            List containing the AudioFile if valid, empty list otherwise
        """
        if self._is_supported_audio_format(path):
            try:
                return [AudioFile(path=path)]
            except (FileNotFoundError, ValueError) as e:
                self._output.write(f"Warning: Could not process {path}: {e}")
                return []
        else:
            self._output.write(
                f"Warning: Unsupported audio format: {path.suffix} ({path.name})"
            )
            return []

    def _process_directory(self, directory: Path) -> list[AudioFile]:
        """Process a directory and find all audio files.

        Args:
            directory: Path to the directory

        Returns:
            List of AudioFile objects found in the directory
        """
        audio_files = []

        for ext in SUPPORTED_AUDIO_FORMATS:
            # Search for both lowercase and uppercase extensions
            for pattern in [f'*{ext}', f'*{ext.upper()}']:
                for file_path in directory.glob(pattern):
                    try:
                        audio_files.append(AudioFile(path=file_path))
                    except (FileNotFoundError, ValueError) as e:
                        self._output.write(
                            f"Warning: Could not process {file_path}: {e}"
                        )

        return audio_files

    def _is_supported_audio_format(self, path: Path) -> bool:
        """Check if the file has a supported audio format.

        Args:
            path: Path to check

        Returns:
            True if the format is supported
        """
        return path.suffix.lower() in SUPPORTED_AUDIO_FORMATS


class CoverImageValidator:
    """Validates cover image files."""

    @staticmethod
    def validate(cover_path: str) -> CoverImage:
        """Validate a cover image file or URL.

        Args:
            cover_path: Path to the cover image or URL

        Returns:
            CoverImage object if valid

        Raises:
            FileNotFoundError: If the image file doesn't exist
            UnsupportedFormatError: If the image format is not supported
            ValueError: If URL is invalid
        """
        # Check if it's a URL
        parsed = urlparse(cover_path)
        if parsed.scheme in ('http', 'https'):
            return CoverImageValidator._validate_url(cover_path)
        else:
            # Handle as local file path
            path = Path(cover_path)
            if not path.exists():
                raise FileNotFoundError(f"Cover image not found: {path}")
            if not path.is_file():
                raise ValueError(f"Cover image path is not a file: {path}")
            if path.suffix.lower() not in SUPPORTED_IMAGE_FORMATS:
                supported = ', '.join(sorted(SUPPORTED_IMAGE_FORMATS))
                raise UnsupportedFormatError(
                    f"Unsupported image format: {path.suffix}. "
                    f"Supported formats: {supported}"
                )
            return CoverImage(path=path)

    @staticmethod
    def _validate_url(url: str) -> CoverImage:
        """Validate and download a cover image from a URL.

        Args:
            url: URL to the cover image

        Returns:
            CoverImage object with downloaded file

        Raises:
            ValueError: If URL is invalid or download fails
            UnsupportedFormatError: If the image format is not supported
        """
        try:
            # Download the image to a temporary file
            with urllib.request.urlopen(url) as response:
                if response.status != 200:
                    raise ValueError(f"Failed to download image from {url}: HTTP {response.status}")
                
                # Get file extension from URL or content type
                content_type = response.headers.get('content-type', '')
                if content_type.startswith('image/'):
                    ext = '.' + content_type.split('/')[-1]
                else:
                    # Fallback to URL extension
                    path = Path(urlparse(url).path)
                    ext = path.suffix.lower()
                
                if ext not in SUPPORTED_IMAGE_FORMATS:
                    supported = ', '.join(sorted(SUPPORTED_IMAGE_FORMATS))
                    raise UnsupportedFormatError(
                        f"Unsupported image format: {ext}. "
                        f"Supported formats: {supported}"
                    )
                
                # Create temporary file
                with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp_file:
                    tmp_file.write(response.read())
                    tmp_path = Path(tmp_file.name)
                
                return CoverImage(path=tmp_path, is_temp=True)
                
        except Exception as e:
            raise ValueError(f"Failed to download image from {url}: {e}") from e
