# CLAUDE.md

## Overview

This repository contains Colab notebooks for downloading media using tools like yt-dlp, ffmpeg, etc. The notebooks are intended to be run in Google Colab or locally with Jupyter.

## Notebooks

- `Slime.ipynb`: A notebook demonstrating downloading videos from URLs using yt-dlp, with error handling and fallback to `requests` for direct downloads.
- `colab.ipynb`: A setup notebook that mounts Google Drive and installs necessary system packages (ffmpeg, zstd, transmission-cli) and yt-dlp.
- `MultiDownloader.ipynb`: An enhanced multi-downloader application with batch processing, interactive widgets, and support for both direct HTTP/HTTPS downloads and yt-dlp for video platforms.

## Getting Started

### Running in Google Colab

1. Open the notebook in Colab (e.g., upload the .ipynb file to colab.research.google.com).
2. Run the cells sequentially. Start with `colab.ipynb` to mount Google Drive and install dependencies, then use `MultiDownloader.ipynb` or `Slime.ipynb` for downloading.

### Running Locally

1. Install Jupyter: `pip install notebook` or use JupyterLab.
2. Install dependencies: `ffmpeg`, `zstd`, `transmission-cli` (via your package manager), and `yt-dlp` (via pip).
3. Clone the repository and open a notebook with `jupyter notebook Slime.ipynb` or `jupyter notebook MultiDownloader.ipynb`.

## Common Commands

### Install dependencies (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y ffmpeg zstd transmission-cli
python3 -m pip install --user -U yt-dlp
```

### Launch Jupyter Notebook

```bash
jupyter notebook
```

### Running a specific notebook

```bash
jupyter nbconvert --to notebook --execute Slime.ipynb --output Slime_executed.ipynb
jupyter nbconvert --to notebook --execute MultiDownloader.ipynb --output MultiDownloader_executed.ipynb
```

### Testing

There are no formal tests. To verify functionality, run the notebook cells and verify that downloads succeed.

## Code Structure

- Notebooks are self-contained and contain both Markdown explanations and executable code cells.
- The notebooks rely on external tools (ffmpeg, yt-dlp) which must be installed in the runtime environment.
- No separate source code or modules; all logic resides within the notebook cells.

## Guidelines for Future Changes

- Keep notebooks self-explanatory with Markdown cells.
- When adding new functionality, ensure that required external tools are documented in the setup cell.
- Avoid hardcoding paths; use relative paths or environment variables where possible.
- If adding Python packages, prefer installing via `pip` in a notebook cell with the `--user` flag or provide a `requirements.txt`.

## Notes

- The repository is minimal; there is no `setup.py`, `requirements.txt`, or CI configuration.
- For any modifications, ensure that the notebooks remain functional in a fresh Colab environment (i.e., they should install dependencies themselves).
