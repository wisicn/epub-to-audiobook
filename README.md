# EPUB to Audiobook Converter

A Python command-line tool that converts EPUB eBooks into audiobooks using Microsoft Edge's Text-to-Speech (TTS) technology. This project leverages the powerful `edge-tts` library to generate high-quality audio from your favorite books.

## Features

- ✨ **Multiple Output Formats**: Choose between individual chapter MP3 files or a single combined audiobook
- 🎤 **Multiple Voices**: Support for all Microsoft Edge TTS voices in various languages
- ⚡ **Customizable Speech**: Adjust speaking rate and volume to your preference
- 📚 **Chapter Recognition**: Automatically extracts and converts all chapters from EPUB files
- 🔄 **Progress Tracking**: Real-time conversion progress for each chapter
- 🎯 **Smart Processing**: Continues conversion even if individual chapters encounter errors
- 📁 **Organized Output**: Clean, organized file naming for easy navigation

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Required Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

**Note on pydub**: If you want to create a single combined audiobook file (`--format single`), you'll also need ffmpeg:

- **macOS** (using Homebrew):
  ```bash
  brew install ffmpeg
  ```

- **Ubuntu/Debian**:
  ```bash
  sudo apt-get install ffmpeg
  ```

- **Windows**: Download and install ffmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)

## Usage

### Basic Usage

Convert an EPUB file with default settings (individual chapter files):

```bash
python epub_to_audiobook.py path/to/your/book.epub
```

### Single Combined Audiobook

Create a single MP3 file containing the entire book:

```bash
python epub_to_audiobook.py path/to/your/book.epub --format single
```

### Command Line Options

```bash
python epub_to_audiobook.py [OPTIONS] EPUB_FILE

Positional Arguments:
  EPUB_FILE              Path to the EPUB file to convert

Optional Arguments:
  -h, --help             Show this help message and exit
  -o, --output OUTPUT    Output directory for audio files (default: "output")
  -f, --format {individual,single}
                         Output format: 'individual' for separate MP3 files per chapter (default),
                         'single' for one combined MP3 file
  -v, --voice VOICE      TTS voice to use (default: "en-US-AriaNeural")
  -r, --rate RATE        Speaking rate, e.g., '+10%' or '-20%' (default: "+0%")
  --volume VOLUME        Volume adjustment, e.g., '+10%' or '-20%' (default: "+0%")
  --list-voices          List all available voices and exit
```

### Examples

**Example 1: List all available voices**
```bash
python epub_to_audiobook.py --list-voices
```

**Example 2: Use a specific voice**
```bash
python epub_to_audiobook.py book.epub --voice "en-GB-RyanNeural"
```

**Example 3: Adjust speaking rate and volume**
```bash
python epub_to_audiobook.py book.epub --rate "+15%" --volume "+10%"
```

**Example 4: Custom output directory with single file**
```bash
python epub_to_audiobook.py book.epub --output my_audiobook --format single
```

**Example 5: Complete example with all options**
```bash
python epub_to_audiobook.py my_book.epub \
    --output audiobook_output \
    --format single \
    --voice "en-US-AriaNeural" \
    --rate "+10%" \
    --volume "+5%"
```

## Voice Selection

To see all available voices, run:
```bash
python epub_to_audiobook.py --list-voices
```

This will display a list of all Microsoft Edge TTS voices with their language codes, genders, and friendly names. Some popular voice options include:

- `en-US-AriaNeural` - American English Female (Neural)
- `en-GB-RyanNeural` - British English Male (Neural)
- `en-AU-NatashaNeural` - Australian English Female (Neural)
- `en-CA-ClaraNeural` - Canadian English Female (Neural)

## Output

### Individual Chapter Files (Default)

When using the default `individual` format, the converter creates:
```
output/
├── chapter_001_Chapter_Title.mp3
├── chapter_002_Chapter_Title.mp3
├── chapter_003_Chapter_Title.mp3
└── ...
```

### Single Audiobook File

When using `--format single`, the converter creates:
```
output/
├── book_title_audiobook.mp3
```

Each chapter in the single file is separated by a 1-second silence for natural breaks.

## How It Works

1. **EPUB Parsing**: The tool reads the EPUB file and extracts all text content from each chapter
2. **Text Processing**: HTML tags are removed, HTML entities are decoded, and text is cleaned
3. **Text-to-Speech**: Each chapter is converted to audio using Microsoft Edge TTS
4. **Audio Generation**: Audio is generated in MP3 format for each chapter
5. **Output**: Chapters are saved as individual files or combined into a single audiobook

## Requirements

See `requirements.txt` for the complete list of dependencies:

- `edge-tts>=6.1.9` - Microsoft Edge Text-to-Speech
- `ebooklib>=0.18` - EPUB library for Python
- `pydub>=0.25.1` - Audio processing library (optional, for single file output)

## Troubleshooting

### "Error: Missing required package"

Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### "pydub is not installed" warning

Install pydub for single file output support:
```bash
pip install pydub
```

### No audio in output

Ensure ffmpeg is installed if using `--format single`:
- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt-get install ffmpeg`

### "EPUB file not found"

Check that the file path to your EPUB file is correct and the file exists.

## License

This project is open source and available under the MIT License.

## Credits

- **[edge-tts](https://github.com/rany2/edge-tts)** by rany2 - Microsoft Edge Text-to-Speech for Python
- **[ebooklib](https://github.com/aerkalov/ebooklib)** - Python library for working with EPUB files
- **[pydub](https://github.com/jiaaro/pydub)** - Simple and easy audio manipulation

## Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## Support

If you encounter any issues or have questions, please open an issue on the GitHub repository.

---

**Note**: This tool uses Microsoft's Edge TTS service, which may be subject to usage limits. For production use or large batch conversions, please review Microsoft's terms of service.

