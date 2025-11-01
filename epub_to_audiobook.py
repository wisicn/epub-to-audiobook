#!/usr/bin/env python3
"""
EPUB to Audiobook Converter
Converts EPUB files to audiobooks using Microsoft Edge TTS
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import List, Optional
import argparse

try:
    import edge_tts
    from ebooklib import epub
except ImportError as e:
    print(f"Error: Missing required package: {e}")
    print("Please install required packages:")
    print("pip install edge-tts ebooklib")
    sys.exit(1)

# Try to import pydub for combining audio files
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False


class EPUBToAudiobookConverter:
    """Converts EPUB files to audiobooks using edge-tts"""

    def __init__(self, voice: str = "en-US-AriaNeural", rate: str = "+0%", volume: str = "+0%"):
        """
        Initialize the converter

        Args:
            voice: TTS voice to use (default: en-US-AriaNeural)
            rate: Speaking rate (e.g., "+10%", "-20%")
            volume: Volume adjustment (e.g., "+10%", "-20%")
        """
        self.voice = voice
        self.rate = rate
        self.volume = volume
        self.audio_segments: List[bytes] = []

    def extract_text_from_epub(self, epub_path: str) -> List[tuple]:
        """
        Extract text content from EPUB file

        Args:
            epub_path: Path to the EPUB file

        Returns:
            List of tuples containing (chapter_title, text_content)
        """
        book = epub.read_epub(epub_path)
        chapters = []

        # Get all items from the book
        all_items = list(book.get_items())

        # First try: Extract from spine (reading order)
        if book.spine:
            for spine_item in book.spine:
                # Handle different versions of ebooklib
                if isinstance(spine_item, tuple):
                    item = spine_item[0]
                else:
                    item = spine_item

                # Only process HTML/XHTML items
                if isinstance(item, epub.EpubHtml):
                    title = self._extract_title(item)
                    text = self._extract_and_clean_text(item)

                    if text and text.strip():
                        chapters.append((title, text))

        # Second try: If spine didn't work, get all HTML items
        if not chapters:
            for item in all_items:
                # Only process HTML/XHTML items
                if isinstance(item, epub.EpubHtml):
                    title = self._extract_title(item)
                    text = self._extract_and_clean_text(item)

                    if text and text.strip():
                        chapters.append((title, text))

        return chapters

    def _extract_title(self, item) -> str:
        """Extract title from an EPUB item"""
        # Try multiple title sources
        title = item.get_name()

        if hasattr(item, 'title') and item.title:
            title = item.title
        elif hasattr(item, 'doc_title') and item.doc_title:
            title = item.doc_title
        elif hasattr(item, 'title_name'):
            title = item.title_name

        return title

    def _extract_and_clean_text(self, item) -> str:
        """Extract and clean text from an EPUB item"""
        import re

        # Get text content
        content = item.get_content().decode('utf-8', errors='ignore')

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', content)

        # Decode HTML entities
        html_entities = {
            '&nbsp;': ' ',
            '&amp;': '&',
            '&lt;': '<',
            '&gt;': '>',
            '&quot;': '"',
            '&apos;': "'",
            '&#39;': "'",
        }
        for entity, replacement in html_entities.items():
            text = text.replace(entity, replacement)

        # Remove extra whitespace but preserve paragraph breaks
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        return text

    def _debug_epub_content(self, epub_path: str):
        """Debug function to print information about EPUB content"""
        book = epub.read_epub(epub_path)

        print(f"  - Total items in book: {len(list(book.get_items()))}")

        # Count different item types
        html_items = []
        text_items = []
        image_items = []
        css_items = []

        for item in book.get_items():
            if isinstance(item, epub.EpubHtml):
                html_items.append(item)
            elif item.get_type() == epub.ITEM_IMAGE:
                image_items.append(item)
            elif item.get_type() == epub.ITEM_CSS:
                css_items.append(item)
            else:
                text_items.append(item)

        print(f"  - HTML/XHTML files: {len(html_items)}")
        print(f"  - Image files: {len(image_items)}")
        print(f"  - CSS files: {len(css_items)}")
        print(f"  - Other files: {len(text_items)}")

        print(f"  - Has spine: {bool(book.spine)}")
        if book.spine:
            print(f"  - Spine length: {len(book.spine)}")

        # Show first few HTML items
        if html_items:
            print(f"\n  First few HTML items:")
            for i, item in enumerate(html_items[:5]):
                print(f"    {i+1}. {item.get_name()[:60]}")
                content = item.get_content().decode('utf-8', errors='ignore')
                if len(content) < 50:
                    print(f"       (Very short: {len(content)} bytes)")
                else:
                    # Check if it has actual text
                    import re
                    text_only = re.sub(r'<[^>]+>', '', content)
                    text_only = re.sub(r'\s+', ' ', text_only).strip()
                    print(f"       (Text preview: {text_only[:50]}...)")

        print("\n💡 Suggestions:")
        print("  - This might be a DRM-protected EPUB")
        print("  - The EPUB might be in a different format")
        print("  - Try using a different EPUB file to test")

    async def text_to_speech(self, text: str) -> bytes:
        """
        Convert text to speech using edge-tts

        Args:
            text: Text to convert

        Returns:
            Audio data as bytes
        """
        communicate = edge_tts.Communicate(
            text,
            voice=self.voice,
            rate=self.rate,
            volume=self.volume
        )
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        return audio_data

    async def convert_chapter_to_audio(self, title: str, text: str) -> bytes:
        """
        Convert a single chapter to audio

        Args:
            title: Chapter title
            text: Chapter text

        Returns:
            Audio data
        """
        # Add a pause between chapters
        separator = ". " * 50

        # Combine title, separator, and content
        full_text = f"{title}. {separator}. {text}"

        return await self.text_to_speech(full_text)

    async def convert(self, epub_path: str, output_dir: str = "output", output_format: str = "individual") -> str:
        """
        Convert EPUB file to audiobook

        Args:
            epub_path: Path to the EPUB file
            output_dir: Directory to save audio files
            output_format: Output format - 'individual' for separate MP3s or 'single' for combined file

        Returns:
            Path to the output directory or file
        """
        print(f"Reading EPUB file: {epub_path}")
        chapters = self.extract_text_from_epub(epub_path)

        if not chapters:
            print("\n⚠️  Warning: No text content found in EPUB file")
            print("\nDebugging info:")
            self._debug_epub_content(epub_path)
            return output_dir

        print(f"✓ Found {len(chapters)} chapters")
        print(f"Output format: {output_format}")

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Store paths of all chapter files for potential combining
        chapter_files = []

        # Process each chapter
        for i, (title, text) in enumerate(chapters, 1):
            print(f"Converting chapter {i}/{len(chapters)}: {title[:50]}...")

            try:
                audio_data = await self.convert_chapter_to_audio(title, text)

                # Save chapter audio file
                safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
                safe_title = safe_title[:50]  # Limit filename length
                chapter_file = output_path / f"chapter_{i:03d}_{safe_title}.mp3"

                with open(chapter_file, "wb") as f:
                    f.write(audio_data)

                chapter_files.append(chapter_file)
                print(f"  Saved: {chapter_file.name}")

            except Exception as e:
                print(f"Error processing chapter {i}: {e}")
                continue

        # If single file output was requested, combine all chapters
        if output_format == "single" and chapter_files:
            if not PYDUB_AVAILABLE:
                print("\nWarning: pydub is not installed, cannot create single file")
                print("Individual chapter files have been saved instead")
                print("To enable single file output, install pydub:")
                print("  pip install pydub")
            else:
                await self.combine_chapters(chapter_files, output_path, epub_path)

        print(f"\nConversion complete! Audio files saved to: {output_path.absolute()}")
        return str(output_path.absolute())

    async def combine_chapters(self, chapter_files: List[Path], output_path: Path, epub_path: str):
        """
        Combine multiple chapter MP3 files into a single audiobook

        Args:
            chapter_files: List of paths to chapter MP3 files
            output_path: Output directory path
            epub_path: Path to the original EPUB file
        """
        print("\nCombining chapters into single audiobook file...")

        # Get book title for filename
        book_title = Path(epub_path).stem
        output_file = output_path / f"{book_title}_audiobook.mp3"

        # Load and concatenate all audio files
        combined = AudioSegment.empty()

        for i, chapter_file in enumerate(chapter_files, 1):
            print(f"  Adding chapter {i}/{len(chapter_files)}: {chapter_file.name}")
            audio = AudioSegment.from_mp3(str(chapter_file))

            # Add a short silence between chapters (1 second)
            if i < len(chapter_files):
                silence = AudioSegment.silent(duration=1000)
                audio = audio + silence

            combined += audio

        # Export the combined audio
        combined.export(str(output_file), format="mp3")
        print(f"Single audiobook saved as: {output_file.name}")


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Convert EPUB files to audiobooks using Microsoft Edge TTS"
    )
    parser.add_argument("epub_file", help="Path to the EPUB file")
    parser.add_argument(
        "-o", "--output", default="output",
        help="Output directory for audio files (default: output)"
    )
    parser.add_argument(
        "-f", "--format", dest="output_format", choices=["individual", "single"],
        default="individual",
        help="Output format: 'individual' for separate MP3 files per chapter (default), 'single' for one combined MP3 file"
    )
    parser.add_argument(
        "-v", "--voice", default="en-US-AriaNeural",
        help="TTS voice to use (default: en-US-AriaNeural)"
    )
    parser.add_argument(
        "-r", "--rate", default="+0%",
        help="Speaking rate, e.g., '+10%' or '-20%' (default: +0%%)"
    )
    parser.add_argument(
        "--volume", default="+0%",
        help="Volume adjustment, e.g., '+10%' or '-20%' (default: +0%%)"
    )
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available voices and exit"
    )

    args = parser.parse_args()

    # List available voices if requested
    if args.list_voices:
        print("\nAvailable voices:")
        print("-" * 60)
        voices = await edge_tts.list_voices()
        for voice in voices:
            print(f"{voice['ShortName']:25} | {voice['Locale']:10} | {voice['Gender']:10} | {voice['FriendlyName']}")
        return

    # Check if EPUB file exists
    if not os.path.exists(args.epub_file):
        print(f"Error: EPUB file not found: {args.epub_file}")
        sys.exit(1)

    # Create converter and convert
    converter = EPUBToAudiobookConverter(
        voice=args.voice,
        rate=args.rate,
        volume=args.volume
    )

    await converter.convert(args.epub_file, args.output, args.output_format)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nConversion interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

