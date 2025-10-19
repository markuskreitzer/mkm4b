"""FFmpeg-based audio converter service."""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Protocol

from .constants import (
    AUDIOBOOK_BITRATE,
    AUDIOBOOK_CHANNELS,
    AUDIOBOOK_CODEC,
    AUDIOBOOK_SAMPLE_RATE,
)
from .exceptions import ConversionError, FFmpegNotFoundError
from .models import ConversionRequest


class OutputWriter(Protocol):
    """Protocol for writing output messages."""

    def write(self, message: str) -> None:
        """Write a message."""
        ...


class FFmpegConverter:
    """Converts audio files to M4B format using FFmpeg."""

    def __init__(self, output_writer: OutputWriter):
        """Initialize the converter.

        Args:
            output_writer: Writer for output messages
        """
        self._output = output_writer
        self._validate_ffmpeg_available()

    def _validate_ffmpeg_available(self) -> None:
        """Verify that FFmpeg is installed and available."""
        try:
            subprocess.run(
                ['ffmpeg', '-version'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            raise FFmpegNotFoundError(
                "FFmpeg is not installed or not in PATH. "
                "Please install FFmpeg: https://ffmpeg.org/download.html"
            ) from e

    def convert(self, request: ConversionRequest) -> Path:
        """Convert audio files to M4B format.

        Args:
            request: Conversion request with all necessary parameters

        Returns:
            Path to the created M4B file

        Raises:
            ConversionError: If conversion fails or output file exists
        """
        # Check if output file already exists
        if request.output_path.exists():
            raise ConversionError(f"Output file already exists: {request.output_path}")

        self._print_file_list(request)

        concat_file_path = self._create_concat_file(request.audio_files)

        try:
            command = self._build_ffmpeg_command(request, concat_file_path)
            self._execute_ffmpeg(command, request.output_path)
            self._print_success(request.output_path)
            return request.output_path
        finally:
            self._cleanup_concat_file(concat_file_path)
            if request.cover:
                request.cover.cleanup()

    def _print_file_list(self, request: ConversionRequest) -> None:
        """Print the list of files to be converted."""
        self._output.write(f"Found {len(request.audio_files)} audio file(s)")
        for i, audio_file in enumerate(request.audio_files, 1):
            self._output.write(f"  {i}. {audio_file.name}")

    def _create_concat_file(self, audio_files: list) -> Path:
        """Create temporary concat file for FFmpeg.

        Args:
            audio_files: List of AudioFile objects to concatenate

        Returns:
            Path to the temporary concat file
        """
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.txt',
            delete=False
        ) as concat_file:
            for audio_file in audio_files:
                # Escape single quotes for FFmpeg concat demuxer
                escaped_path = str(audio_file.absolute_path).replace("'", "'\\''")
                concat_file.write(f"file '{escaped_path}'\n")

            return Path(concat_file.name)

    def _build_ffmpeg_command(
        self,
        request: ConversionRequest,
        concat_file_path: Path
    ) -> list[str]:
        """Build the FFmpeg command for conversion.

        Args:
            request: Conversion request
            concat_file_path: Path to the concat file

        Returns:
            FFmpeg command as a list of arguments
        """
        command = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', str(concat_file_path),
        ]

        # Add cover image as input if provided
        if request.cover:
            command.extend(['-i', str(request.cover.absolute_path)])

        # Audio encoding settings
        command.extend([
            '-c:a', AUDIOBOOK_CODEC,
            '-b:a', AUDIOBOOK_BITRATE,
            '-ar', AUDIOBOOK_SAMPLE_RATE,
            '-ac', AUDIOBOOK_CHANNELS,
        ])

        # Map cover image if provided
        if request.cover:
            command.extend([
                '-c:v', 'png',
                '-map', '0:a',
                '-map', '1:v',
                '-disposition:v:0', 'attached_pic',
            ])

        # Add metadata
        command.extend(self._build_metadata_args(request.metadata))

        # Output format and file
        command.extend([
            '-f', 'ipod',
            str(request.output_path)
        ])

        return command

    def _build_metadata_args(self, metadata) -> list[str]:
        """Build metadata arguments for FFmpeg.

        Args:
            metadata: AudioBookMetadata object

        Returns:
            List of FFmpeg metadata arguments
        """
        args = []

        if metadata.title:
            args.extend(['-metadata', f'title={metadata.title}'])

        if metadata.author:
            args.extend(['-metadata', f'artist={metadata.author}'])
            args.extend(['-metadata', f'album_artist={metadata.author}'])

        return args

    def _execute_ffmpeg(self, command: list[str], output_path: Path) -> None:
        """Execute the FFmpeg command.

        Args:
            command: FFmpeg command to execute
            output_path: Expected output file path

        Raises:
            ConversionError: If FFmpeg execution fails
        """
        self._output.write(f"\nConverting to M4B: {output_path.name}")

        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        if process.returncode != 0:
            raise ConversionError(
                f"FFmpeg conversion failed:\n{process.stderr}"
            )

    def _print_success(self, output_path: Path) -> None:
        """Print success message with file information.

        Args:
            output_path: Path to the created file
        """
        self._output.write(f"\nSuccess! Created: {output_path}")

        if output_path.exists():
            file_size_mb = output_path.stat().st_size / (1024 * 1024)
            self._output.write(f"File size: {file_size_mb:.2f} MB")

    def _cleanup_concat_file(self, concat_file_path: Path) -> None:
        """Remove the temporary concat file.

        Args:
            concat_file_path: Path to the concat file to remove
        """
        try:
            os.unlink(concat_file_path)
        except OSError:
            # Best effort cleanup - don't fail if we can't delete
            pass
