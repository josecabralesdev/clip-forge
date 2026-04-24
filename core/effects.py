import subprocess
import os

class TransitionEffect:
    """Efectos de transición básicos usando FFmpeg"""
    
    TRANSITIONS = {
        'none': 'Sin transición',
        'fade': 'Fundido',
        'dissolve': 'Disolver',
        'slide_left': 'Deslizar Izquierda',
        'slide_right': 'Deslizar Derecha',
        'zoom_in': 'Zoom Entrada',
        'wipe': 'Limpiar'
    }
    
    def __init__(self):
        self.duration = 1.0  # segundos por defecto
    
    def get_filter(self, transition_type, duration=1.0):
        """Retorna el filtro FFmpeg para la transición"""
        filters = {
            'fade': f'fade=t=out:d={duration}',
            'dissolve': f'fade=t=in:d={duration}:alpha=1',
            'slide_left': f'crop=iw:ih:iw*t/{duration}:0',
            'zoom_in': f'scale=iw*1.1:ih*1.1,crop=iw:ih:iw*0.05:ih*0.05',
        }
        return filters.get(transition_type, '')


class VideoFilter:
    """Filtros básicos de video"""
    
    FILTERS = {
        'brightness': 'Brillo',
        'contrast': 'Contraste', 
        'saturation': 'Saturación',
        'blur': 'Desenfoque',
        'sharpen': 'Nitidez',
        'grayscale': 'Escala de grises',
        'sepia': 'Sepia',
        'vignette': 'Viñeta',
        'speed': 'Velocidad'
    }
    
    def apply_filter(self, input_path, output_path, filter_type, 
                     value=1.0, callback=None):
        """Aplica un filtro al video"""
        filter_map = {
            'brightness': f'eq=brightness={value-1:.2f}',
            'contrast': f'eq=contrast={value:.2f}',
            'saturation': f'eq=saturation={value:.2f}',
            'blur': f'boxblur={max(1, int(value*3))}:1',
            'sharpen': f'unsharp=5:5:{value:.1f}:5:5:0',
            'grayscale': 'hue=s=0',
            'sepia': 'colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131',
            'vignette': f'vignette=PI/{max(1, 10-int(value*3))}'
        }
        
        vf = filter_map.get(filter_type, '')
        if not vf:
            return
        
        cmd = [
            'ffmpeg', '-y',
            '-i', input_path,
            '-vf', vf,
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '23',
            '-c:a', 'copy',
            output_path
        ]
        
        import threading
        def run():
            try:
                subprocess.run(cmd, capture_output=True)
                if callback:
                    callback(True, output_path)
            except Exception as e:
                print(f"Error aplicando filtro: {e}")
                if callback:
                    callback(False, None)
        
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()