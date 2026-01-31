# Nightcore Maker

A Python script that creates nightcore versions (sped-up music) of your favorite songs with anime wallpapers.

## Why this project?

I don't even know myself. I just wanna do something fun 💀

## Requirements

- Python 3.8+
- FFmpeg
- yt-dlp (optional, only for YouTube/SoundCloud URLs)

### Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**Windows:** Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### Installation

```bash
git clone https://github.com/y2-znt/nightcore-maker.git
cd nightcore-maker
```

### (Recommended) Create a virtual environment
```bash
python -m venv .venv
```

### Activate it:
#### macOS / Linux
```bash
source .venv/bin/activate
```

#### Windows (PowerShell)
```bash
.venv\Scripts\activate
```

### Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage
```bash
python nightcore.py
```

Choose input method:
- `f` - Local audio file
- `u` - URL (YouTube/SoundCloud)

Output: `[filename]_nightcore.mp4`

## Dependencies

- `requests` - Wallpaper downloads from Wallhaven API
- `yt-dlp` - Audio downloads from YouTube/SoundCloud (optional)
