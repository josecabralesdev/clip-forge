import subprocess
import os
import json
import threading
from pathlib import Path
import numpy as np

class VideoEngine:
    """Motor principal de video usando FFmpeg - optimizado para hardware limitado"""
    
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
        self.cache_dir = Path.home() / '.clipforge' / 'cache'
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.preview_size = (640, 360)  # Resolución reducida para preview
        
    def _find_ffmpeg(self):
        result = subprocess.run(['which', 'ffmpeg'], 
                               capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout.strip()
        return 'ffmpeg'
    
    def get_video_info(self, filepath):
        """Obtiene información del video con ffprobe"""
        cmd = [
            'ffprobe', '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            filepath
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            data = json.loads(result.stdout)
            
            info = {
                'filepath': filepath,
                'duration': 0,
                'width': 0,
                'height': 0,
                'fps': 30,
                'has_audio': False,
                'size': os.path.getsize(filepath)
            }
            
            for stream in data.get('streams', []):
                if stream['codec_type'] == 'video':
                    info['width'] = stream.get('width', 0)
                    info['height'] = stream.get('height', 0)
                    fps_str = stream.get('r_frame_rate', '30/1')
                    num, den = fps_str.split('/')
                    info['fps'] = float(num) / float(den)
                    info['duration'] = float(
                        stream.get('duration', 
                        data['format'].get('duration', 0))
                    )
                elif stream['codec_type'] == 'audio':
                    info['has_audio'] = True
                    if info['duration'] == 0:
                        info['duration'] = float(
                            stream.get('duration', 0)
                        )
            
            if info['duration'] == 0:
                info['duration'] = float(
                    data['format'].get('duration', 0)
                )
            
            return info
        except Exception as e:
            print(f"Error obteniendo info: {e}")
            return None
    
    def extract_thumbnail(self, filepath, timestamp=0, size=(160, 90)):
        """Extrae thumbnail de un video"""
        cache_file = self.cache_dir / f"thumb_{hash(filepath)}_{timestamp}.jpg"
        
        if cache_file.exists():
            return str(cache_file)
        
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(timestamp),
            '-i', filepath,
            '-vframes', '1',
            '-vf', f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=decrease',
            '-q:v', '5',
            str(cache_file)
        ]
        
        try:
            subprocess.run(cmd, capture_output=True, timeout=10)
            if cache_file.exists():
                return str(cache_file)
        except Exception as e:
            print(f"Error extrayendo thumbnail: {e}")
        return None
    
    def extract_frame(self, filepath, timestamp):
        """Extrae un frame específico para preview"""
        cache_file = self.cache_dir / f"frame_{hash(filepath)}_{timestamp:.2f}.jpg"
        
        if cache_file.exists():
            return str(cache_file)
        
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(timestamp),
            '-i', filepath,
            '-vframes', '1',
            '-vf', f'scale={self.preview_size[0]}:{self.preview_size[1]}:force_original_aspect_ratio=decrease,pad={self.preview_size[0]}:{self.preview_size[1]}:(ow-iw)/2:(oh-ih)/2',
            str(cache_file)
        ]
        
        try:
            subprocess.run(cmd, capture_output=True, timeout=5)
            if cache_file.exists():
                return str(cache_file)
        except Exception as e:
            print(f"Error extrayendo frame: {e}")
        return None
    
    def trim_video(self, input_path, output_path, start_time, end_time, 
                   callback=None):
        """Recorta video sin re-encodear (ultra rápido)"""
        duration = end_time - start_time
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(start_time),
            '-i', input_path,
            '-t', str(duration),
            '-c', 'copy',  # Sin re-encodear
            output_path
        ]
        
        def run():
            try:
                subprocess.run(cmd, capture_output=True)
                if callback:
                    callback(True)
            except Exception as e:
                print(f"Error recortando: {e}")
                if callback:
                    callback(False)
        
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()
    
    def crop_aspect_ratio(self, input_path, output_path, aspect_ratio, 
                           callback=None):
        """Recorta el aspect ratio del video"""
        ratios = {
            '16:9': (16, 9),
            '9:16': (9, 16),
            '4:3': (4, 3),
            '1:1': (1, 1),
            '21:9': (21, 9),
            '4:5': (4, 5)
        }
        
        if aspect_ratio not in ratios:
            return
            
        w_ratio, h_ratio = ratios[aspect_ratio]
        
        # Filtro FFmpeg para crop inteligente
        crop_filter = (
            f"crop=if(gt(iw/ih\\,{w_ratio}/{h_ratio})\\,"
            f"ih*{w_ratio}/{h_ratio}\\,iw):"
            f"if(gt(iw/ih\\,{w_ratio}/{h_ratio})\\,"
            f"ih\\,iw*{h_ratio}/{w_ratio})"
        )
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vf', crop_filter,
            '-c:v', 'libx264',
            '-preset', 'ultrafast',  # Optimizado para CPU lenta
            '-crf', '23',
            '-c:a', 'copy',
            output_path
        ]
        
        def run():
            try:
                process = subprocess.Popen(
                    cmd, 
                    stderr=subprocess.PIPE, 
                    universal_newlines=True
                )
                process.wait()
                if callback:
                    callback(True)
            except Exception as e:
                print(f"Error en crop: {e}")
                if callback:
                    callback(False)
        
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()