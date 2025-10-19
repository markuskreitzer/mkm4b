"""Command-line interface for mkm4b."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .converter import FFmpegConverter
from .exceptions import MkmException
from .finder import AudioFileFinder, CoverImageValidator
from .models import AudioBookMetadata, ConversionRequest


class ConsoleWriter:
    """Writes messages to the console."""

    def write(self, message: str) -> None:
        """Write a message to stdout."""
        print(message)

    def write_error(self, message: str) -> None:
        """Write an error message to stderr."""
        print(message, file=sys.stderr)


class CLI:
    """Command-line interface handler."""

    def __init__(self):
        """Initialize the CLI."""
        self._console = ConsoleWriter()
        self._file_finder = AudioFileFinder(output_writer=self._console)
        self._converter = FFmpegConverter(output_writer=self._console)

    def run(self, args: Optional[list[str]] = None) -> int:
        """Run the CLI application.

        Args:
            args: Command-line arguments (defaults to sys.argv)

        Returns:
            Exit code (0 for success, 1 for error)
        """
        try:
            parsed_args = self._parse_arguments(args)
            self._execute(parsed_args)
            return 0
        except MkmException as e:
            self._console.write_error(f"Error: {e}")
            return 1
        except KeyboardInterrupt:
            self._console.write_error("\nOperation cancelled by user")
            return 1
        except Exception as e:
            self._console.write_error(f"Unexpected error: {e}")
            return 1

    def _parse_arguments(self, args: Optional[list[str]]) -> argparse.Namespace:
        """Parse command-line arguments.

        Args:
            args: Arguments to parse (None uses sys.argv)

        Returns:
            Parsed arguments
        """
        parser = argparse.ArgumentParser(
            prog='mkm4b',
            description='Convert audio files to M4B audiobook format',
            epilog=(
                'Example: mkm4b *.mp3 -o audiobook.m4b '
                '--title "My Book" --author "Author Name" --cover cover.jpg'
            )
        )

        parser.add_argument(
            'files',
            nargs='+',
            help='Audio files or directories to convert'
        )

        parser.add_argument(
            '-o', '--output',
            required=True,
            help='Output M4B file path'
        )

        parser.add_argument(
            '--title',
            help='Audiobook title'
        )

        parser.add_argument(
            '--author',
            help='Audiobook author'
        )

        parser.add_argument(
            '--cover',
            help='Cover image file or URL (PNG, JPG, WebP, etc.)'
        )

        return parser.parse_args(args)

    def _execute(self, args: argparse.Namespace) -> None:
        """Execute the conversion based on parsed arguments.

        Args:
            args: Parsed command-line arguments

        Raises:
            MkmException: If conversion fails
        """
        # Find audio files
        audio_files = self._file_finder.find_audio_files(args.files)

        if not audio_files:
            raise MkmException("No audio files found")

        # Validate cover image if provided
        cover = None
        if args.cover:
            cover = CoverImageValidator.validate(args.cover)

        # Prepare output path
        output_path = self._prepare_output_path(args.output)

        # Create metadata
        metadata = AudioBookMetadata(
            title=args.title,
            author=args.author
        )

        # Create conversion request
        request = ConversionRequest(
            audio_files=audio_files,
            output_path=output_path,
            metadata=metadata,
            cover=cover
        )

        # Execute conversion
        self._converter.convert(request)

    def _prepare_output_path(self, output: str) -> Path:
        """Prepare and validate the output path.

        Args:
            output: Output path string

        Returns:
            Path object with .m4b extension

        Raises:
            MkmException: If output path is invalid
        """
        output_path = Path(output)

        # Ensure .m4b extension
        if output_path.suffix.lower() != '.m4b':
            output_path = output_path.with_suffix('.m4b')

        # Check if parent directory exists
        if output_path.parent != Path('.') and not output_path.parent.exists():
            raise MkmException(
                f"Output directory does not exist: {output_path.parent}"
            )

        return output_path


def main() -> None:
    """Entry point for the CLI application."""
    cli = CLI()
    exit_code = cli.run()
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
