import subprocess
import threading
import re
import os
from pathlib import Path

class VideoExporter:
    """Exportador de video optimizado para Pentium + 6GB RAM"""
    
    PRESETS = {
        'fast_preview': {
            'name': 'Vista Previa Rápida',
            'codec': 'libx264',
            'preset': 'ultrafast',
            'crf': '28',
            'resolution': '854x480',
            'audio_bitrate': '128k'
        },
        'web_720p': {
            'name': 'Web HD 720p',
            'codec': 'libx264', 
            'preset': 'medium',
            'crf': '23',
            'resolution': '1280x720',
            'audio_bitrate': '192k'
        },
        'web_1080p': {
            'name': 'Full HD 1080p',
            'codec': 'libx264',
            'preset': 'slow',
            'crf': '20',
            'resolution': '1920x1080',
            'audio_bitrate': '192k'
        },
        'mobile': {
            'name': 'Móvil Vertical',
            'codec': 'libx264',
            'preset': 'medium', 
            'crf': '25',
            'resolution': '720x1280',
            'audio_bitrate': '128k'
        },
        'gif': {
            'name': 'GIF Animado',
            'codec': 'gif',
            'preset': None,
            'crf': None,
            'resolution': '480x270',
            'audio_bitrate': None
        }
    }
    
    def __init__(self):
        self.current_process = None
        self.is_exporting = False
    
    def export(self, timeline_data, output_path, preset_name='web_720p',
               progress_callback=None, complete_callback=None):
        """Exporta el proyecto final"""
        preset = self.PRESETS.get(preset_name, self.PRESETS['web_720p'])
        
        def run():
            self.is_exporting = True
            try:
                # Paso 1: Crear lista de archivos para concatenar
                temp_dir = Path.home() / '.clipforge' / 'temp'
                temp_dir.mkdir(parents=True, exist_ok=True)
                
                segments = self._prepare_segments(
                    timeline_data, temp_dir, progress_callback
                )
                
                if not segments:
                    if complete_callback:
                        complete_callback(False, "No hay segmentos")
                    return
                
                # Paso 2: Concatenar todos los segmentos
                concat_file = temp_dir / 'concat.txt'
                with open(concat_file, 'w') as f:
                    for seg in segments:
                        f.write(f"file '{seg}'\n")
                
                # Paso 3: Exportar final
                cmd = self._build_export_cmd(
                    str(concat_file), output_path, preset
                )
                
                self.current_process = subprocess.Popen(
                    cmd,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                
                # Monitorear progreso
                total_duration = sum(
                    item.get('duration', 0) 
                    for item in timeline_data.get('video_tracks', [])
                )
                
                for line in self.current_process.stderr:
                    if progress_callback and 'time=' in line:
                        time_match = re.search(r'time=(\d+):(\d+):(\d+)', line)
                        if time_match and total_duration > 0:
                            h, m, s = map(int, time_match.groups())
                            current = h * 3600 + m * 60 + s
                            progress = min(100, int(current / total_duration * 100))
                            progress_callback(progress)
                
                self.current_process.wait()
                
                # Limpiar temporales
                self._cleanup_temp(temp_dir)
                
                if complete_callback:
                    complete_callback(True, output_path)
                    
            except Exception as e:
                print(f"Error exportando: {e}")
                if complete_callback:
                    complete_callback(False, str(e))
            finally:
                self.is_exporting = False
        
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()
    
    def _prepare_segments(self, timeline_data, temp_dir, progress_cb):
        """Prepara los segmentos de video"""
        segments = []
        video_items = timeline_data.get('video_tracks', [])
        
        for i, item in enumerate(video_items):
            if item['type'] == 'video':
                seg_path = str(temp_dir / f'seg_{i:03d}.mp4')
                
                start = item.get('trim_start', 0)
                duration = item.get('duration', 0)
                
                cmd = [
                    'ffmpeg', '-y',
                    '-ss', str(start),
                    '-i', item['filepath'],
                    '-t', str(duration),
                    '-c:v', 'libx264',
                    '-preset', 'ultrafast',
                    '-crf', '23',
                    '-c:a', 'aac',
                    seg_path
                ]
                subprocess.run(cmd, capture_output=True)
                
                if os.path.exists(seg_path):
                    segments.append(seg_path)
                    
            elif item['type'] == 'image':
                seg_path = str(temp_dir / f'seg_{i:03d}.mp4')
                duration = item.get('duration', 3)
                
                cmd = [
                    'ffmpeg', '-y',
                    '-loop', '1',
                    '-i', item['filepath'],
                    '-t', str(duration),
                    '-c:v', 'libx264',
                    '-preset', 'ultrafast',
                    '-r', '30',
                    '-pix_fmt', 'yuv420p',
                    seg_path
                ]
                subprocess.run(cmd, capture_output=True)
                
                if os.path.exists(seg_path):
                    segments.append(seg_path)
        
        return segments
    
    def _build_export_cmd(self, concat_file, output_path, preset):
        """Construye el comando FFmpeg para exportar"""
        cmd = [
            'ffmpeg', '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_file,
        ]
        
        if preset.get('resolution'):
            w, h = preset['resolution'].split('x')
            cmd += ['-vf', f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2']
        
        if preset['codec'] == 'gif':
            cmd += ['-c:v', 'gif']
        else:
            cmd += [
                '-c:v', preset['codec'],
                '-preset', preset.get('preset', 'medium'),
                '-crf', str(preset.get('crf', '23')),
                '-c:a', 'aac',
                '-b:a', preset.get('audio_bitrate', '192k'),
                '-movflags', '+faststart'
            ]
        
        cmd.append(output_path)
        return cmd
    
    def cancel(self):
        """Cancela la exportación"""
        if self.current_process:
            self.current_process.terminate()
            self.is_exporting = False
    
    def _cleanup_temp(self, temp_dir):
        """Limpia archivos temporales"""
        for f in temp_dir.glob('seg_*.mp4'):
            try:
                f.unlink()
            except:
                pass
        for f in temp_dir.glob('concat.txt'):
            try:
                f.unlink()
            except:
                pass