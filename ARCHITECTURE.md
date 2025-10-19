# mkm4b Architecture

## Overview

This codebase follows **Clean Architecture** and **SOLID principles** as advocated by Robert C. Martin (Uncle Bob).

## Design Principles Applied

### 1. Single Responsibility Principle (SRP)
Each module has one reason to change:
- `models.py` - Domain entities and value objects
- `converter.py` - FFmpeg conversion logic only
- `finder.py` - File discovery and validation only
- `cli.py` - Command-line interface concerns only
- `constants.py` - Configuration values
- `exceptions.py` - Error types

### 2. Dependency Inversion Principle (DIP)
- Services depend on abstractions (Protocol classes) not concrete implementations
- `OutputWriter` protocol allows dependency injection for testing
- No hardcoded `print()` or `sys.stderr` in business logic

### 3. Open/Closed Principle (OCP)
- Easy to extend (e.g., add new audio formats, new output writers)
- Core logic doesn't need modification for extensions

### 4. Interface Segregation Principle (ISP)
- Small, focused protocols (e.g., `OutputWriter`)
- Clients depend only on methods they use

### 5. Liskov Substitution Principle (LSP)
- `ConsoleWriter` can be substituted with any `OutputWriter` implementation
- All models are immutable and well-validated

## Module Responsibilities

```
src/mkm4b/
├── __init__.py          # Public API exports only
├── models.py            # Domain models (immutable, validated)
│   ├── AudioFile        # Value object for audio files
│   ├── CoverImage       # Value object for cover images
│   ├── AudioBookMetadata # Value object for metadata
│   └── ConversionRequest # Aggregate root
│
├── constants.py         # Configuration (no magic values)
├── exceptions.py        # Domain exceptions (no sys.exit!)
│
├── finder.py            # File discovery service
│   ├── AudioFileFinder       # Finds and validates audio files
│   └── CoverImageValidator   # Validates cover images
│
├── converter.py         # Audio conversion service
│   └── FFmpegConverter       # Handles FFmpeg subprocess
│
└── cli.py               # CLI adapter layer
    ├── ConsoleWriter    # Console output implementation
    └── CLI              # Argument parsing and orchestration
```

## Key Improvements Over Original Code

### Original Problems
1. ❌ Everything in `__init__.py` (violates SRP)
2. ❌ `sys.exit()` everywhere (untestable, brittle)
3. ❌ Magic numbers scattered in code
4. ❌ Mixed concerns (CLI + business logic)
5. ❌ Global state and side effects
6. ❌ Difficult to test or extend

### Solutions Applied
1. ✅ **Separation of Concerns** - Each file has single responsibility
2. ✅ **Dependency Injection** - Services accept protocol interfaces
3. ✅ **Exception Handling** - Use exceptions instead of `sys.exit()`
4. ✅ **Immutable Models** - Frozen dataclasses with validation
5. ✅ **No Global State** - Pure functions and classes
6. ✅ **Testable** - Every component can be tested in isolation
7. ✅ **Named Constants** - No magic values
8. ✅ **Clean Imports** - `__init__.py` exports public API only

## Testing Strategy (Future)

Each layer can be tested independently:

```python
# Test models
def test_audio_file_validation():
    with pytest.raises(FileNotFoundError):
        AudioFile(path=Path("nonexistent.mp3"))

# Test converter with mock output writer
def test_converter_builds_correct_ffmpeg_command():
    writer = MockWriter()
    converter = FFmpegConverter(output_writer=writer)
    # Test command building without running FFmpeg

# Test finder with temporary files
def test_finder_discovers_audio_files():
    writer = MockWriter()
    finder = AudioFileFinder(output_writer=writer)
    # Test with temp directory

# Test CLI without subprocess calls
def test_cli_parses_arguments():
    cli = CLI()
    # Test argument validation
```

## Error Handling Philosophy

- **Domain Layer**: Raises domain exceptions
- **Service Layer**: Raises specific errors (FFmpegNotFoundError, ConversionError)
- **CLI Layer**: Catches all exceptions and converts to exit codes
- **No `sys.exit()` in business logic** - makes code testable

## Extensibility Examples

### Add New Output Format
1. Create new converter class implementing same protocol
2. No changes to existing code needed

### Add Progress Bar
1. Create `ProgressBarWriter` implementing `OutputWriter`
2. Inject into services
3. Zero changes to business logic

### Add Batch Processing
1. Create new use case in separate module
2. Reuse existing models and services
3. No changes to core logic

## Would Bob Martin Approve?

**YES**, because:
- ✅ Each class is small and focused
- ✅ Functions do one thing well
- ✅ Dependencies point inward (toward domain)
- ✅ Easy to test (no global state)
- ✅ Easy to extend (open/closed)
- ✅ Clear boundaries between layers
- ✅ Domain models have no dependencies
- ✅ Business logic doesn't know about CLI or stdout

## Performance

Despite the clean architecture, performance remains excellent:
- FFmpeg does all heavy lifting (written in C)
- Python overhead is minimal (just orchestration)
- No intermediate files or buffering
- Direct stream processing
- Clean code ≠ slow code
