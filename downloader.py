#!/usr/bin/env python3
import asyncio
import aiohttp
import aiofiles
import m3u8
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urljoin
import time

MAX_WORKERS = int(os.getenv('MAX_WORKERS', 20))

class M3U8Downloader:
    def __init__(self, url, filename, output_dir='/downloads'):
        self.url = url
        self.filename = filename
        self.output_dir = Path(output_dir)
        self.temp_dir = self.output_dir / f'temp_{filename}'
        self.output_dir.mkdir(exist_ok=True)
        self.temp_dir.mkdir(exist_ok=True)
        
    async def download_segment(self, session, segment_url, segment_path, index, total):
        """Download a single segment with retry logic"""
        retries = 3
        for attempt in range(retries):
            try:
                async with session.get(segment_url, timeout=30) as response:
                    if response.status == 200:
                        content = await response.read()
                        async with aiofiles.open(segment_path, 'wb') as f:
                            await f.write(content)
                        print(f'[{index+1}/{total}] Downloaded segment {segment_path.name}')
                        return True
                    else:
                        print(f'Failed to download {segment_url}: HTTP {response.status}')
            except Exception as e:
                if attempt < retries - 1:
                    print(f'Retry {attempt+1}/{retries} for segment {index+1}')
                    await asyncio.sleep(1)
                else:
                    print(f'Error downloading segment {index+1}: {str(e)}')
                    return False
        return False
    
    async def download_all_segments(self, segments):
        """Download all segments in parallel"""
        print(f'\nDownloading {len(segments)} segments with {MAX_WORKERS} parallel workers...')
        
        connector = aiohttp.TCPConnector(limit=MAX_WORKERS)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = []
            for i, segment in enumerate(segments):
                segment_url = urljoin(self.url, segment.uri)
                segment_path = self.temp_dir / f'segment_{i:05d}.ts'
                task = self.download_segment(session, segment_url, segment_path, i, len(segments))
                tasks.append(task)
            
            results = await asyncio.gather(*tasks)
            
        successful = sum(results)
        print(f'\nDownload complete: {successful}/{len(segments)} segments successful')
        return successful == len(segments)
    
    def merge_segments(self):
        """Merge all segments using ffmpeg"""
        print('\nMerging segments with ffmpeg...')
        
        # Create a file list for ffmpeg
        list_file = self.temp_dir / 'segments.txt'
        segment_files = sorted(self.temp_dir.glob('segment_*.ts'))
        
        with open(list_file, 'w') as f:
            for segment_file in segment_files:
                f.write(f"file '{segment_file.absolute()}'\n")
        
        output_file = self.output_dir / f'{self.filename}.mp4'
        
        # Use ffmpeg to concatenate
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', str(list_file),
            '-c', 'copy',
            '-y',
            str(output_file)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print(f'\n✓ Video saved to: {output_file}')
                return True
            else:
                print(f'\n✗ FFmpeg error: {result.stderr}')
                return False
        except Exception as e:
            print(f'\n✗ Error running ffmpeg: {str(e)}')
            return False
    
    def cleanup(self):
        """Remove temporary files"""
        print('\nCleaning up temporary files...')
        import shutil
        try:
            shutil.rmtree(self.temp_dir)
            print('✓ Cleanup complete')
        except Exception as e:
            print(f'Warning: Cleanup failed: {str(e)}')
    
    async def process(self):
        """Main processing function"""
        start_time = time.time()
        print(f'Processing: {self.filename}')
        print(f'URL: {self.url}')
        
        try:
            # Parse m3u8 playlist
            print('\nFetching m3u8 playlist...')
            playlist = m3u8.load(self.url)
            
            if not playlist.segments:
                print('✗ No segments found in playlist')
                return False
            
            # Download all segments in parallel
            success = await self.download_all_segments(playlist.segments)
            if not success:
                print('✗ Download failed')
                return False
            
            # Merge segments
            if not self.merge_segments():
                return False
            
            # Cleanup
            self.cleanup()
            
            elapsed = time.time() - start_time
            print(f'\n✓ Total time: {elapsed:.2f} seconds')
            return True
            
        except Exception as e:
            print(f'\n✗ Error: {str(e)}')
            import traceback
            traceback.print_exc()
            return False

async def main():
    print('=== M3U8 Parallel Downloader ===\n')
    
    # Check command line arguments
    if len(sys.argv) != 3:
        print('Usage: docker run -v $(pwd)/downloads:/downloads m3u8downloader <filename> <url>')
        print('\nExample:')
        print('  docker run -v $(pwd)/downloads:/downloads m3u8downloader "my-video" "https://example.com/playlist.m3u8"')
        sys.exit(1)
    
    filename = sys.argv[1]
    url = sys.argv[2]
    
    print(f'Filename: {filename}')
    print(f'URL: {url}')
    
    downloader = M3U8Downloader(url, filename)
    success = await downloader.process()
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    asyncio.run(main())
