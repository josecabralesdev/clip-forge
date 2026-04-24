import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import threading
import time
from ui.styles import COLORS, FONTS


class VideoPreview(tk.Frame):
    """Panel de preview del video con controles de reproducción"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS['bg_medium'], **kwargs)
        
        self.current_time = 0
        self.total_time = 0
        self.is_playing = False
        self.fps = 30
        self.play_thread = None
        self.timeline_ref = None
        self.video_engine = None
        self.current_filepath = None
        self.frame_cache = {}
        
        self._build_ui()
        self._show_placeholder()
    
    def _build_ui(self):
        """Construye la UI del preview"""
        # Título del panel
        header = tk.Frame(self, bg=COLORS['bg_medium'], height=35)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="▶ VISTA PREVIA",
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_secondary'],
            font=FONTS['subtitle']
        ).pack(side='left', padx=10, pady=8)
        
        # Indicador de tiempo
        self.time_label = tk.Label(
            header,
            text="00:00:00 / 00:00:00",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_muted'],
            font=FONTS['mono']
        )
        self.time_label.pack(side='right', padx=10)
        
        # Canvas del video
        self.video_canvas = tk.Canvas(
            self,
            bg='#000000',
            highlightthickness=0
        )
        self.video_canvas.pack(fill='both', expand=True, padx=4, pady=4)
        
        # Barra de progreso (clickeable)
        progress_frame = tk.Frame(self, bg=COLORS['bg_medium'], height=20)
        progress_frame.pack(fill='x', padx=4)
        
        self.progress_canvas = tk.Canvas(
            progress_frame,
            bg=COLORS['slider_bg'],
            height=6,
            highlightthickness=0
        )
        self.progress_canvas.pack(fill='x', expand=True, pady=7)
        self.progress_canvas.bind('<Button-1>', self._on_progress_click)
        self.progress_canvas.bind('<B1-Motion>', self._on_progress_drag)
        
        # Barra de progreso visual
        self.progress_fill = self.progress_canvas.create_rectangle(
            0, 0, 0, 6,
            fill=COLORS['accent_primary'],
            outline=''
        )
        
        # Controles de reproducción
        controls = tk.Frame(self, bg=COLORS['bg_medium'], height=50)
        controls.pack(fill='x', padx=4, pady=4)
        
        # Centro los controles
        btn_frame = tk.Frame(controls, bg=COLORS['bg_medium'])
        btn_frame.pack(expand=True)
        
        btn_style = {
            'bg': COLORS['button_dark'],
            'fg': COLORS['text_primary'],
            'activebackground': COLORS['hover'],
            'activeforeground': COLORS['text_primary'],
            'relief': 'flat',
            'padx': 10,
            'pady': 4,
            'font': ('Ubuntu', 12),
            'cursor': 'hand2',
            'borderwidth': 0
        }
        
        # Botón retroceder
        tk.Button(
            btn_frame, text='⏮',
            command=self._go_to_start,
            **btn_style
        ).pack(side='left', padx=2)
        
        # Retroceder 5s
        tk.Button(
            btn_frame, text='⏪',
            command=lambda: self._seek(-5),
            **btn_style
        ).pack(side='left', padx=2)
        
        # Play/Pause (botón principal)
        self.play_btn = tk.Button(
            btn_frame, text='▶',
            command=self._toggle_play,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=14,
            pady=6,
            font=('Ubuntu', 14),
            cursor='hand2',
            borderwidth=0
        )
        self.play_btn.pack(side='left', padx=4)
        
        # Avanzar 5s
        tk.Button(
            btn_frame, text='⏩',
            command=lambda: self._seek(5),
            **btn_style
        ).pack(side='left', padx=2)
        
        # Ir al final
        tk.Button(
            btn_frame, text='⏭',
            command=self._go_to_end,
            **btn_style
        ).pack(side='left', padx=2)
        
        # Control de volumen
        vol_frame = tk.Frame(controls, bg=COLORS['bg_medium'])
        vol_frame.pack(side='right', padx=10)
        
        tk.Label(
            vol_frame, text='🔊',
            bg=COLORS['bg_medium'],
            fg=COLORS['text_secondary'],
            font=('Ubuntu', 10)
        ).pack(side='left')
        
        self.vol_var = tk.IntVar(value=80)
        vol_slider = tk.Scale(
            vol_frame,
            from_=0, to=100,
            orient='horizontal',
            variable=self.vol_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            length=80,
            showvalue=False
        )
        vol_slider.pack(side='left')
        
        # Indicador resolución
        self.res_label = tk.Label(
            controls,
            text="640×360",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_muted'],
            font=FONTS['small']
        )
        self.res_label.pack(side='left', padx=10)
    
    def _show_placeholder(self):
        """Muestra pantalla de bienvenida"""
        self.video_canvas.delete('all')
        
        w = self.video_canvas.winfo_width() or 400
        h = self.video_canvas.winfo_height() or 225
        
        # Fondo negro
        self.video_canvas.create_rectangle(
            0, 0, w, h, fill='#000000', outline=''
        )
        
        # Logo/texto
        self.video_canvas.create_text(
            w // 2, h // 2 - 20,
            text="⚒",
            font=('Ubuntu', 40),
            fill=COLORS['accent_primary']
        )
        self.video_canvas.create_text(
            w // 2, h // 2 + 30,
            text="ClipForge",
            font=('Ubuntu', 18, 'bold'),
            fill=COLORS['text_primary']
        )
        self.video_canvas.create_text(
            w // 2, h // 2 + 55,
            text="Arrastra archivos al timeline para comenzar",
            font=FONTS['small'],
            fill=COLORS['text_muted']
        )
    
    def show_frame(self, frame_path):
        """Muestra un frame en el canvas"""
        try:
            img = Image.open(frame_path)
            
            # Escalar para mantener proporción
            canvas_w = self.video_canvas.winfo_width()
            canvas_h = self.video_canvas.winfo_height()
            
            if canvas_w <= 1 or canvas_h <= 1:
                return
            
            img_w, img_h = img.size
            scale = min(canvas_w / img_w, canvas_h / img_h)
            new_w = int(img_w * scale)
            new_h = int(img_h * scale)
            
            img = img.resize((new_w, new_h), Image.LANCZOS)
            
            # Fondo negro
            self.video_canvas.delete('all')
            self.video_canvas.create_rectangle(
                0, 0, canvas_w, canvas_h,
                fill='#000000', outline=''
            )
            
            # Centrar imagen
            x = (canvas_w - new_w) // 2
            y = (canvas_h - new_h) // 2
            
            photo = ImageTk.PhotoImage(img)
            self.video_canvas.create_image(x, y, image=photo, anchor='nw')
            self._current_photo = photo  # Evitar GC
            
        except Exception as e:
            print(f"Error mostrando frame: {e}")
    
    def set_video(self, filepath, video_info):
        """Carga un video para preview"""
        self.current_filepath = filepath
        self.total_time = video_info.get('duration', 0)
        self.current_time = 0
        self.is_playing = False
        self.play_btn.config(text='▶')
        self._update_ui()
        
        if self.timeline_ref:
            self.timeline_ref.set_playhead(0)
        
        # Mostrar primer frame
        if self.video_engine:
            frame_path = self.video_engine.extract_frame(filepath, 0)
            if frame_path:
                self.show_frame(frame_path)
    
    def _toggle_play(self):
        """Toggle play/pause"""
        self.is_playing = not self.is_playing
        
        if self.is_playing:
            self.play_btn.config(text='⏸')
            self._start_playback()
        else:
            self.play_btn.config(text='▶')
    
    def _start_playback(self):
        """Inicia la reproducción (simulada con frames)"""
        def play_loop():
            # Intentar mantener ~15 FPS para preview (FFmpeg es lento)
            target_fps = 15
            frame_interval = 1.0 / target_fps
            
            while self.is_playing and self.current_time < self.total_time:
                start_loop = time.time()
                
                if self.current_filepath and self.video_engine:
                    # Extraer y mostrar frame
                    frame_path = self.video_engine.extract_frame(
                        self.current_filepath,
                        self.current_time
                    )
                    if frame_path:
                        self.after(0, lambda fp=frame_path: self.show_frame(fp))
                
                # Actualizar UI
                self.after(0, self._update_ui)
                if self.timeline_ref:
                    self.after(0, lambda t=self.current_time: 
                              self.timeline_ref.set_playhead(t))
                
                # Avanzar tiempo
                self.current_time += frame_interval
                
                # Controlar velocidad
                elapsed = time.time() - start_loop
                sleep_time = max(0, frame_interval - elapsed)
                time.sleep(sleep_time)
            
            if self.current_time >= self.total_time:
                self.is_playing = False
                self.current_time = 0
                self.after(0, lambda: self.play_btn.config(text='▶'))
                self.after(0, self._update_ui)
        
        self.play_thread = threading.Thread(target=play_loop)
        self.play_thread.daemon = True
        self.play_thread.start()
    
    def _update_ui(self):
        """Actualiza la UI de reproducción"""
        self._update_time_label()
        self._update_progress_bar()
    
    def _update_time_label(self):
        """Actualiza el label de tiempo"""
        def format_time(seconds):
            h = int(seconds // 3600)
            m = int((seconds % 3600) // 60)
            s = int(seconds % 60)
            return f"{h:02d}:{m:02d}:{s:02d}"
        
        self.time_label.config(
            text=f"{format_time(self.current_time)} / {format_time(self.total_time)}"
        )
    
    def _update_progress_bar(self):
        """Actualiza la barra de progreso"""
        if self.total_time > 0:
            width = self.progress_canvas.winfo_width()
            progress_x = int((self.current_time / self.total_time) * width)
            self.progress_canvas.coords(
                self.progress_fill, 0, 0, progress_x, 6
            )
    
    def _on_progress_click(self, event):
        """Click en la barra de progreso"""
        width = self.progress_canvas.winfo_width()
        if width > 0 and self.total_time > 0:
            ratio = event.x / width
            self.current_time = ratio * self.total_time
            self._update_ui()
            
            if self.timeline_ref:
                self.timeline_ref.set_playhead(self.current_time)
            
            # Forzar actualización de frame
            self._seek(0)
    
    def _on_progress_drag(self, event):
        self._on_progress_click(event)
    
    def _seek(self, seconds):
        """Salta X segundos"""
        self.current_time = max(
            0, min(self.total_time, self.current_time + seconds)
        )
        self._update_ui()
        
        if self.current_filepath and self.video_engine:
            frame_path = self.video_engine.extract_frame(
                self.current_filepath, self.current_time
            )
            if frame_path:
                self.show_frame(frame_path)
    
    def _go_to_start(self):
        self.current_time = 0
        self._update_ui()
    
    def _go_to_end(self):
        self.current_time = self.total_time
        self._update_ui()