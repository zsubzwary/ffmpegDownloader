# M3U8 Parallel Downloader

A fast, Docker-based m3u8 downloader that fetches video segments in parallel and merges them with ffmpeg.

## Quick Start

### Pull from Docker Hub (recommended):
```bash
docker pull yourusername/m3u8downloader:latest
```

### Or build locally:
```bash
docker build -t m3u8downloader .
```

### Run with a single command (works on all OS):
```bash
docker run -v "$(pwd)/downloads:/downloads" m3u8downloader "filename" "https://example.com/playlist.m3u8"
```

That's it! Your video will be saved to `downloads/filename.mp4`

> **Note:** The quotes around `"$(pwd)/downloads:/downloads"` make it work universally across Linux, Mac, Windows PowerShell, and WSL.

## Usage Examples

### Basic usage (Universal - works on all OS):
```bash
docker run -v "$(pwd)/downloads:/downloads" m3u8downloader "my-video" "https://stream.example.com/playlist.m3u8"
```

### With custom parallel workers (default is 20):
```bash
docker run -e MAX_WORKERS=30 -v "$(pwd)/downloads:/downloads" m3u8downloader "concert" "https://example.com/live.m3u8"
```

### Using absolute path (recommended for production):
```bash
docker run -v "/absolute/path/to/downloads:/downloads" m3u8downloader "video" "https://example.com/playlist.m3u8"
```

### Windows CMD only (if quotes don't work):
```cmd
docker run -v %cd%/downloads:/downloads m3u8downloader "my-video" "https://example.com/playlist.m3u8"
```

## Features

- **⚡ Fast Parallel Downloads** - Downloads up to 20 segments simultaneously
- **🔄 Auto Retry** - Retries failed segments up to 3 times
- **📊 Progress Tracking** - Real-time download status
- **🧹 Auto Cleanup** - Removes temporary files after merge
- **🐳 Single Command** - No complex setup required
- **🌍 Cross-Platform** - Works on Linux, Mac, and Windows

## Publishing to Docker Hub

### 1. Build and tag:
```bash
docker build -t yourusername/m3u8downloader:latest .
```

### 2. Push to Docker Hub:
```bash
docker push yourusername/m3u8downloader:latest
```

### 3. Users can then run directly (universal command):
```bash
docker run -v "$(pwd)/downloads:/downloads" yourusername/m3u8downloader "video" "https://example.com/playlist.m3u8"
```

## How It Works

1. **Parse** - Fetches and parses the m3u8 playlist
2. **Download** - Downloads all .ts segments in parallel (20 at a time)
3. **Merge** - Uses ffmpeg to concatenate segments (no re-encoding)
4. **Cleanup** - Removes temporary segment files

## Configuration

### Adjust parallel workers:
```bash
docker run -e MAX_WORKERS=30 -v "$(pwd)/downloads:/downloads" m3u8downloader "file" "url"
```

### Custom output directory:
```bash
docker run -v "/path/to/your/folder:/downloads" m3u8downloader "file" "url"
```

## Performance

Typical speedup compared to standard ffmpeg:
- **Standard ffmpeg**: Sequential download, 10-30 minutes for 1-hour video
- **This tool**: Parallel download, 2-5 minutes for same video

*Actual speed depends on network bandwidth and server limits*

## Troubleshooting

**Command not found?**
- Make sure Docker is installed and running

**Permission denied on downloads folder?**
- Create the folder first: `mkdir downloads`
- Or use absolute path: `-v /full/path/to/downloads:/downloads`

**Slow downloads?**
- Increase workers: `-e MAX_WORKERS=40`
- Check your internet speed
- Server may be rate limiting

**FFmpeg errors?**
- Verify the m3u8 URL is accessible
- Check that segments use standard formats

## File Structure

```
.
├── Dockerfile
├── downloader.py
└── downloads/          # Mount this folder
    └── your-video.mp4  # Output appears here
```

## Requirements

- Docker installed
- Internet connection
- Sufficient disk space (at least 2x final video size during processing)

## License

MIT License - Feel free to use and modify!
