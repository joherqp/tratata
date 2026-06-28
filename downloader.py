import re
import requests
import subprocess
import sys
from pathlib import Path
from tqdm import tqdm

DOWNLOAD_DIR = Path("/content/drive/MyDrive/Downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

YT_PATTERNS = [
    r'youtube\.com/watch\?',
    r'youtu\.be/',
    r'youtube\.com/playlist\?',
    r'youtube\.com/shorts/',
]

def is_youtube_url(url):
    return any(re.search(p, url) for p in YT_PATTERNS)

def download_youtube(url, filename=None):
    if not filename:
        outtmpl = str(DOWNLOAD_DIR / '%(title)s.%(ext)s')
        path = None
    else:
        outtmpl = str(DOWNLOAD_DIR / filename)
        path = DOWNLOAD_DIR / filename
        if path.exists():
            print(f"[SKIP] File sudah ada: {path.resolve()}")
            return

    cmd = ['yt-dlp', '-o', outtmpl, '--newline', '--no-playlist', '--merge-output-format', 'mp4', url]
    print("[YT] Mendownload video...")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in proc.stdout:
        print(line, end='')
    proc.wait()

    if proc.returncode != 0:
        print(f"[ERROR] Gagal mendownload video")
        sys.exit(1)

    if path:
        print(f"[OK] Tersimpan: {path.resolve()}")
    else:
        print("[OK] Selesai")

def download_http(url, filename=None):
    try:
        resp = requests.get(url, stream=True, timeout=30)
        resp.raise_for_status()
    except Exception as e:
        print(f"[ERROR] Gagal mengunduh: {e}")
        sys.exit(1)

    if not filename:
        filename = url.rsplit('/', 1)[-1].split('?')[0] or 'download'

    if '.' not in filename:
        filename = f'{filename}.bin'

    path = DOWNLOAD_DIR / filename
    if path.exists():
        print(f"[SKIP] File sudah ada: {path.resolve()}")
        return

    total = int(resp.headers.get('content-length', 0))
    with open(path, 'wb') as f, tqdm(
        desc=filename, total=total, unit='B', unit_scale=True, unit_divisor=1024
    ) as bar:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))

    print(f"[OK] Tersimpan: {path.resolve()}")

def download(url, filename=None):
    if is_youtube_url(url):
        download_youtube(url, filename)
    else:
        download_http(url, filename)

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description="Downloader - unduh file dari URL")
    parser.add_argument('url', nargs='?', help="Link URL")
    parser.add_argument('-n', '--name', help="Nama file (opsional)")
    args = parser.parse_args()

    if args.url:
        download(args.url, args.name)
    else:
        url = input("Link URL: ").strip()
        filename = input("Nama file (opsional, Enter untuk skip): ").strip()
        download(url, filename or None)
