#!/usr/bin/env python3
"""
MultiDownloader.py
A command-line utility to download files via HTTP/HTTPS (with progress bar)
or via yt-dlp (for YouTube and other supported sites). Supports batch processing,
custom output filenames, and saving to a specified directory.

Usage examples:
    # Download a list of URLs from a file using direct HTTP download
    python MultiDownloader.py --urls urls.txt --output ./downloads

    # Download YouTube videos using yt-dlp
    python MultiDownloader.py -u "https://youtu.be/..." -u "https://youtu.be/..." --use-ytdlp

    # Provide custom names (one per line) matching the order of URLs
    python MultiDownloader.py -u url1 url2 --names names.txt --output ./my_files

Dependencies:
    - requests
    - tqdm
    - yt-dlp (optional, needed for --use-ytdlp)
    - ffmpeg (recommended for yt-dlp post-processing)

Before running, ensure dependencies are installed:
    pip install requests tqdm yt-dlp
    # For yt-dlp full functionality, also install ffmpeg (system package)
"""

import argparse
import os
import sys
import subprocess
from urllib.parse import urlparse
import requests
from tqdm import tqdm


def _get_filename_from_url_path(url: str) -> str:
    """Extract filename from URL path, stripping query parameters."""
    parsed = urlparse(url)
    filename = os.path.basename(parsed.path)
    if '?' in filename:
        filename = filename.split('?')[0]
    return filename if filename else 'downloaded_file'


def download_and_save_to_drive(url: str, save_dir: str, custom_filename: str = None) -> tuple[bool, str]:
    """
    Download a file via HTTP/HTTPS using requests with a progress bar.

    Args:
        url: Direct file URL.
        save_dir: Directory to save the file.
        custom_filename: Optional custom name; if without extension, URL's extension is appended.

    Returns:
        (success: bool, message_or_filename: str)
    """
    try:
        os.makedirs(save_dir, exist_ok=True)

        url_derived = _get_filename_from_url_path(url)
        _, url_ext = os.path.splitext(url_derived)

        if custom_filename is None:
            resolved_name = url_derived
        else:
            base, ext = os.path.splitext(custom_filename)
            if not ext and url_ext:
                resolved_name = custom_filename + url_ext
            else:
                resolved_name = custom_filename

        if not resolved_name:
            resolved_name = 'downloaded_file'

        save_path = os.path.join(save_dir, resolved_name)

        print(f"Downloading '{url}' -> '{resolved_name}' ...")
        with requests.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            total = int(r.headers.get('content-length', 0))
            block_size = 8192

            with open(save_path, 'wb') as f, tqdm(
                total=total, unit='B', unit_scale=True,
                desc=resolved_name, ncols=80
            ) as pbar:
                for chunk in r.iter_content(chunk_size=block_size):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))

        print(f"✓ Saved: {resolved_name}\n")
        return True, resolved_name

    except requests.exceptions.RequestException as e:
        return False, f"Request error: {e}"
    except OSError as e:
        return False, f"File I/O error: {e}"
    except Exception as e:
        return False, f"Unexpected error: {e}"


def download_with_ytdlp(url: str, save_dir: str, output_template: str = '%(title)s.%(ext)s') -> tuple[bool, str]:
    """
    Download video/audio using yt-dlp.

    Args:
        url: Video URL (YouTube, etc.)
        save_dir: Directory to save the file.
        output_template: yt-dlp output template.

    Returns:
        (success: bool, message_or_error: str)
    """
    try:
        os.makedirs(save_dir, exist_ok=True)
        output_path = os.path.join(save_dir, output_template)

        cmd = [
            'yt-dlp',
            '--output', output_path,
            '--no-warnings',
            '--progress',
            url
        ]

        print(f"Downloading with yt-dlp: {url}")
        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            err = result.stderr.strip()
            if not err:
                err = result.stdout.strip()
            return False, f"yt-dlp error: {err}"
        else:
            print(f"✓ yt-dlp download completed.\n")
            return True, "yt-dlp download completed"

    except FileNotFoundError:
        return False, "yt-dlp not found. Install it via: pip install yt-dlp"
    except Exception as e:
        return False, f"Unexpected error: {e}"


def read_lines_from_file(path: str) -> list[str]:
    """Read lines from a file, stripping whitespace and ignoring empty lines."""
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def main():
    parser = argparse.ArgumentParser(
        description="MultiDownloader: Batch download via HTTP/HTTPS or yt-dlp."
    )
    parser.add_argument(
        '-u', '--url', action='append', default=[],
        help="Single URL to download. Can be repeated."
    )
    parser.add_argument(
        '-U', '--urls-file', type=str,
        help="Path to a file containing URLs (one per line)."
    )
    parser.add_argument(
        '-n', '--name', action='append', default=[],
        help="Custom name for a corresponding URL. Must match number of URLs."
    )
    parser.add_argument(
        '-N', '--names-file', type=str,
        help="Path to a file containing custom names (one per line)."
    )
    parser.add_argument(
        '--use-ytdlp', action='store_true',
        help="Use yt-dlp for downloading (suitable for YouTube, etc.)."
    )
    parser.add_argument(
        '-o', '--output', type=str, default='./downloads',
        help="Directory where downloaded files will be saved (default: ./downloads)."
    )
    args = parser.parse_args()

    # Collect URLs
    urls = list(args.url)
    if args.urls_file:
        if not os.path.isfile(args.urls_file):
            sys.exit(f"Error: URL file not found: {args.urls_file}")
        urls.extend(read_lines_from_file(args.urls_file))

    if not urls:
        sys.exit("Error: No URLs provided. Use -u/--url or -U/--urls-file.")

    # Collect custom names (if any)
    custom_names = None
    if args.name or args.names_file:
        names = list(args.name)
        if args.names_file:
            if not os.path.isfile(args.names_file):
                sys.exit(f"Error: Names file not found: {args.names_file}")
            names.extend(read_lines_from_file(args.names_file))
        if len(names) != len(urls):
            sys.exit(
                f"Error: Number of custom names ({len(names)}) does not match "
                f"number of URLs ({len(urls)})."
            )
        custom_names = names

    # Process each URL
    success_count = 0
    for idx, url in enumerate(urls):
        name = custom_names[idx] if custom_names else None
        print(f"\n[{idx+1}/{len(urls)}] Processing: {url}")

        if args.use_ytdlp:
            success, msg = download_with_ytdlp(url, args.output)
        else:
            success, msg = download_and_save_to_drive(url, args.output, custom_filename=name)

        if success:
            success_count += 1
            print(f"  Result: {msg}")
        else:
            print(f"  ✗ Failed: {msg}")

    print("\n=== Download Summary ===")
    print(f"Total URLs   : {len(urls)}")
    print(f"Successful   : {success_count}")
    print(f"Failed       : {len(urls) - success_count}")
    print(f"Save directory: {os.path.abspath(args.output)}")


if __name__ == '__main__':
    main()