"""Constants for mkm4b."""

# Supported audio file extensions
SUPPORTED_AUDIO_FORMATS = frozenset({
    '.mp3',
    '.m4a',
    '.aac',
    '.ogg',
    '.wav',
    '.flac',
    '.opus',
    '.wma'
})

# Supported image file extensions for cover art
SUPPORTED_IMAGE_FORMATS = frozenset({
    '.png',
    '.jpg',
    '.jpeg',
    '.bmp',
    '.gif',
    '.webp'
})

# FFmpeg encoding settings optimized for audiobooks
AUDIOBOOK_BITRATE = '64k'
AUDIOBOOK_SAMPLE_RATE = '44100'
AUDIOBOOK_CHANNELS = '2'
AUDIOBOOK_CODEC = 'aac'
