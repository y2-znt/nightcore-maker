import os
import sys
import shutil
import subprocess
import requests
import re
from pathlib import Path
from random import choice

class Colors:
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'

def print_logo():
    logo = fr"""{Colors.PURPLE}
    _   _ _       _     _                           
    | \ | (_) __ _| |__ | |_ ___ ___  _ __ ___       
    |  \| | |/ _` | '_ \| __/ __/ _ \| '__/ _ \      
    | |\  | | (_| | | | | || (_| (_) | | |  __/      
    |_| \_|_|\__, |_| |_|\__\___\___/|_|  \___|      
            |___/                                    
        __  __       _                
        |  \/  | __ _| | _____ _ __    
        | |\/| |/ _` | |/ / _ \ '__|   
        | |  | | (_| |   <  __/ |      
        |_|  |_|\__,_|_|\_\___|_|      
                                        
{Colors.RESET}"""
    print(logo)

def speedup_song(input_path, output_path):
    """Speed up audio using ffmpeg"""
    cmd = [
        'ffmpeg', '-y',
        '-i', input_path,
        '-filter:a', 'asetrate=44100*1.25,aresample=44100',
        '-b:a', '192k',
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to process audio: {e}")

def get_random_image(tmp_dir):
    """Get random anime wallpaper from Wallhaven"""
    queries = [
        'one piece', 'naruto', 'bleach', 'attack on titan',
        'demon slayer', 'jujutsu kaisen', 'my hero academia',
        'tokyo ghoul', 'fullmetal alchemist', 'death note',
        'dragon ball', 'spy x family', 'chainsaw man',
        'vinland saga', 'mob psycho 100', 'hunter x hunter',
        'black clover', 'fire force', 'fairy tail', 'blue lock',
        'boruto', 'parasyte', 'code geass', 
        'neon genesis evangelion', 'trigun', 'sword art online'
    ]
    
    query = choice(queries).replace(' ', '+')
    print(f"{Colors.CYAN}🔍 Searching wallpaper for: {query}{Colors.RESET}")
    
    initial_url = f"https://wallhaven.cc/api/v1/search?q={query}&purity=100&categories=111&ratios=landscape&per_page=24"
    initial_response = requests.get(initial_url).json()
    total_results = initial_response['meta']['total']
    
    if total_results == 0:
        raise Exception(f"No wallpapers found for query {query}")
    
    max_pages = min((total_results + 23) // 24, 48)
    
    import random
    random_page = random.randint(1, max_pages)
    url = f"https://wallhaven.cc/api/v1/search?q={query}&purity=100&categories=111&ratios=landscape&page={random_page}&per_page=24"
    
    response = requests.get(url).json()
    random_index = random.randint(0, len(response['data']) - 1)
    image_url = response['data'][random_index]['path']
    
    print(f"{Colors.CYAN}📸 Selected wallpaper from page {random_page}/{max_pages}{Colors.RESET}")
    
    ext = Path(image_url).suffix or '.jpg'
    image_path = os.path.join(tmp_dir, f'image{ext}')
    
    img_data = requests.get(image_url).content
    with open(image_path, 'wb') as f:
        f.write(img_data)
    
    return image_path

def render_video(image_path, audio_path, output_path):
    """Render final video"""
    cmd = [
        'ffmpeg', '-y',
        '-loop', '1',
        '-i', image_path,
        '-i', audio_path,
        '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2',
        '-c:v', 'libx264',
        '-preset', 'ultrafast',
        '-crf', '23',
        '-c:a', 'copy',
        '-pix_fmt', 'yuv420p',
        '-shortest',
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to create video: {e}")

def download_audio_from_url(url, tmp_dir):
    """Download audio from YouTube or SoundCloud using yt-dlp"""
    output_template = os.path.join(tmp_dir, '%(title)s.%(ext)s')
    cmd = [
        'yt-dlp',
        '-x',
        '--audio-format', 'mp3',
        '--audio-quality', '0',
        '-o', output_template,
        url
    ]
    
    try:
        subprocess.run(cmd, check=True)
        mp3_files = [f for f in os.listdir(tmp_dir) if f.endswith('.mp3')]
        if mp3_files:
            return os.path.join(tmp_dir, mp3_files[0])
        else:
            raise Exception("Failed to find downloaded audio file")
    except subprocess.CalledProcessError as e:
        raise Exception(f"Failed to download audio: {e}")

def main():
    pid = os.getpid()
    tmp_dir = os.path.join('.nightcore', 'tmp', str(pid))
    
    try:
        os.makedirs(tmp_dir, exist_ok=True)
        
        print_logo()
        print(f"{Colors.PURPLE}Welcome to Nightcore Maker{Colors.RESET}")
        print(f"{Colors.CYAN}Choose your input method:{Colors.RESET}")
        print(f"{Colors.YELLOW}f{Colors.RESET} - Local file")
        print(f"{Colors.YELLOW}u{Colors.RESET} - URL (YouTube, SoundCloud)")
        
        choice_input = input(f"{Colors.CYAN}Enter your choice (f/u): {Colors.RESET}").strip().lower()
        
        if choice_input == 'f':
            input_path = input(f"{Colors.CYAN}Enter the path to your audio file: {Colors.RESET}").strip()
            if not os.path.exists(input_path):
                raise Exception("The file does not exist.")
            file_stem = Path(input_path).stem
            output_name = file_stem
            output_name = output_name.replace(' ', '-')
            output_name = re.sub(r'-+', '-', output_name).strip('-')
            
        elif choice_input == 'u':
            audio_url = input(f"{Colors.CYAN}Enter the URL (YouTube or SoundCloud): {Colors.RESET}").strip()
            print(f"{Colors.CYAN}📥 Downloading audio from URL...{Colors.RESET}")
            
            if shutil.which('yt-dlp') is None:
                print(f"{Colors.RED}Error: yt-dlp is not installed. Please install it first:{Colors.RESET}")
                print(f"{Colors.YELLOW}pip install yt-dlp{Colors.RESET}")
                sys.exit(1)
            
            input_path = download_audio_from_url(audio_url, tmp_dir)
            output_name = Path(input_path).stem
            output_name = output_name.replace(' ', '-')
            output_name = re.sub(r'-+', '-', output_name).strip('-')
            
        else:
            raise Exception("Invalid choice. Please use 'f' for file or 'u' for URL.")
        
        output = f"{output_name}-nightcore.mp4"
        
        print(f"{Colors.CYAN}🎧 Processing your audio...{Colors.RESET}")
        nightcore_audio = os.path.join(tmp_dir, 'nightcore.mp3')
        speedup_song(input_path, nightcore_audio)
        
        print(f"{Colors.CYAN}🖼️  Finding an anime wallpaper...{Colors.RESET}")
        image_path = get_random_image(tmp_dir)
        
        print(f"{Colors.CYAN}🎥 Creating your nightcore video...{Colors.RESET}")
        render_video(image_path, nightcore_audio, output)
        
        print(f"\n{Colors.GREEN}✅ Nightcore video successfully generated!{Colors.RESET}")
        print(f"{Colors.GREEN}Output file: {Colors.RESET}{Colors.YELLOW}{output}{Colors.RESET}")
        
        cleanup = input(f"\n{Colors.CYAN}Do you want to cleanup temp folder? (y/n): {Colors.RESET}").strip().lower()
        if cleanup == 'y':
            shutil.rmtree(tmp_dir, ignore_errors=True)
            
    except Exception as e:
        print(f"{Colors.RED}Error: {e}{Colors.RESET}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()