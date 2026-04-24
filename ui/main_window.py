import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pathlib import Path
from PIL import Image, ImageTk

from ui.styles import COLORS, FONTS, apply_dark_theme
from ui.timeline import Timeline, TimelineItem
from ui.preview import VideoPreview
from ui.properties_panel import PropertiesPanel
from core.video_engine import VideoEngine
from core.exporter import VideoExporter


class MediaBrowser(tk.Frame):
    """Panel del navegador de medios"""
    
    def __init__(self, parent, on_add_to_timeline, **kwargs):
        super().__init__(parent, bg=COLORS['bg_medium'], **kwargs)
        
        self.on_add_to_timeline = on_add_to_timeline
        self.media_items = []
        self.video_engine = VideoEngine()
        
        self._build_ui()
    
    def _build_ui(self):
        """Construye el browser de medios"""
        # Header
        header = tk.Frame(self, bg=COLORS['bg_medium'], height=35)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="📁 MEDIOS",
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_secondary'],
            font=FONTS['subtitle']
        ).pack(side='left', padx=10, pady=8)
        
        # Botones de importar
        import_frame = tk.Frame(self, bg=COLORS['bg_medium'])
        import_frame.pack(fill='x', padx=4, pady=4)
        
        for text, cmd, color in [
            ('🎬 Video', self._import_video, COLORS['timeline_video']),
            ('🎵 Audio', self._import_audio, COLORS['timeline_audio']),
            ('🖼 Imagen', self._import_image, COLORS['timeline_image']),
        ]:
            btn = tk.Button(
                import_frame, text=text,
                command=cmd,
                bg=COLORS['bg_dark'],
                fg=color,
                activebackground=COLORS['bg_light'],
                activeforeground=color,
                relief='flat',
                padx=6, pady=4,
                font=FONTS['small'],
                cursor='hand2',
                borderwidth=1
            )
            btn.pack(side='left', padx=2, expand=True, fill='x')
        
        tk.Frame(self, bg=COLORS['border'], height=1).pack(fill='x')
        
        # Lista de medios con scroll
        list_frame = tk.Frame(self, bg=COLORS['bg_medium'])
        list_frame.pack(fill='both', expand=True)
        
        self.canvas = tk.Canvas(
            list_frame,
            bg=COLORS['bg_medium'],
            highlightthickness=0
        )
        
        scrollbar = ttk.Scrollbar(
            list_frame,
            orient='vertical',
            command=self.canvas.yview
        )
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        
        self.media_frame = tk.Frame(self.canvas, bg=COLORS['bg_medium'])
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.media_frame, anchor='nw'
        )
        
        self.media_frame.bind(
            '<Configure>',
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox('all')
            )
        )
        
        self.canvas.bind('<Configure>', self._on_canvas_resize)
        
        # Placeholder
        self.placeholder = tk.Label(
            self.media_frame,
            text="📂\n\nImporta medios\no arrastra archivos\naquí",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_muted'],
            font=FONTS['body'],
            justify='center'
        )
        self.placeholder.pack(expand=True, pady=40)
        
        # Drag and drop
        self.media_frame.bind('<ButtonRelease-1>', self._on_drop)
    
    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(
            self.canvas_window, width=event.width
        )
    
    def _import_video(self):
        files = filedialog.askopenfilenames(
            title="Importar Videos",
            filetypes=[
                ("Videos", "*.mp4 *.avi *.mov *.mkv *.webm *.flv *.wmv"),
                ("Todos", "*.*")
            ]
        )
        for f in files:
            self._add_media(f, 'video')
    
    def _import_audio(self):
        files = filedialog.askopenfilenames(
            title="Importar Audio",
            filetypes=[
                ("Audio", "*.mp3 *.wav *.ogg *.flac *.aac *.m4a"),
                ("Todos", "*.*")
            ]
        )
        for f in files:
            self._add_media(f, 'audio')
    
    def _import_image(self):
        files = filedialog.askopenfilenames(
            title="Importar Imágenes",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.bmp *.gif *.webp"),
                ("Todos", "*.*")
            ]
        )
        for f in files:
            self._add_media(f, 'image')
    
    def _add_media(self, filepath, media_type):
        """Agrega un archivo de media a la lista"""
        if self.placeholder.winfo_viewable():
            self.placeholder.pack_forget()
        
        # Frame del item
        item_frame = tk.Frame(
            self.media_frame,
            bg=COLORS['bg_panel'],
            cursor='hand2'
        )
        item_frame.pack(fill='x', padx=4, pady=2)
        
        type_colors = {
            'video': COLORS['timeline_video'],
            'audio': COLORS['timeline_audio'],
            'image': COLORS['timeline_image']
        }
        type_icons = {'video': '🎬', 'audio': '🎵', 'image': '🖼'}
        
        color = type_colors.get(media_type, COLORS['text_muted'])
        
        # Indicador de tipo
        tk.Frame(
            item_frame, bg=color, width=4
        ).pack(side='left', fill='y')
        
        # Thumbnail
        thumb_label = tk.Label(
            item_frame,
            bg=COLORS['bg_panel'],
            width=8, height=4
        )
        thumb_label.pack(side='left', padx=4, pady=4)
        
        # Info
        info_frame = tk.Frame(item_frame, bg=COLORS['bg_panel'])
        info_frame.pack(side='left', fill='both', expand=True, padx=4)
        
        name = os.path.basename(filepath)
        tk.Label(
            info_frame,
            text=f"{type_icons[media_type]} {name[:25]}",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_primary'],
            font=FONTS['small'],
            anchor='w'
        ).pack(anchor='w')
        
        size_label = tk.Label(
            info_frame,
            text="Cargando...",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=FONTS['small'],
            anchor='w'
        )
        size_label.pack(anchor='w')
        
        # Botón agregar al timeline
        add_btn = tk.Button(
            item_frame,
            text='+',
            command=lambda f=filepath, t=media_type: 
                    self.on_add_to_timeline(f, t),
            bg=COLORS['bg_dark'],
            fg=color,
            activebackground=COLORS['bg_light'],
            activeforeground=color,
            relief='flat',
            padx=8, pady=4,
            font=('Ubuntu', 14, 'bold'),
            cursor='hand2'
        )
        add_btn.pack(side='right', padx=4)
        
        # Hover effects
        def on_enter(e):
            item_frame.config(bg=COLORS['hover'])
        def on_leave(e):
            item_frame.config(bg=COLORS['bg_panel'])
        
        item_frame.bind('<Enter>', on_enter)
        item_frame.bind('<Leave>', on_leave)
        item_frame.bind(
            '<Double-Button-1>',
            lambda e, f=filepath, t=media_type:
                self.on_add_to_timeline(f, t)
        )
        
        # Guardar referencia
        media_data = {
            'filepath': filepath,
            'type': media_type,
            'frame': item_frame,
            'size_label': size_label,
            'thumb_label': thumb_label
        }
        self.media_items.append(media_data)
        
        # Cargar info en background
        def load_info():
            info = self.video_engine.get_video_info(filepath)
            if info:
                size_mb = info['size'] / 1024 / 1024
                dur = info['duration']
                m, s = int(dur // 60), int(dur % 60)
                
                self.after(0, lambda: size_label.config(
                    text=f"{m}:{s:02d} • {size_mb:.1f}MB"
                ))
                
                # Thumbnail
                thumb_path = self.video_engine.extract_thumbnail(filepath)
                if thumb_path and media_type != 'audio':
                    try:
                        img = Image.open(thumb_path)
                        img = img.resize((64, 36), Image.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        self.after(0, lambda p=photo: (
                            thumb_label.config(image=p),
                            setattr(thumb_label, '_photo', p)
                        ))
                    except:
                        pass
            else:
                size_mb = os.path.getsize(filepath) / 1024 / 1024
                self.after(0, lambda: size_label.config(
                    text=f"{size_mb:.1f}MB"
                ))
        
        thread = threading.Thread(target=load_info)
        thread.daemon = True
        thread.start()
    
    def _on_drop(self, event):
        """Maneja el soltado de archivos (básico para Linux/X11)"""
        try:
            # En Linux/X11, los archivos suelen venir como una lista de URIs
            data = self.tk.call('selection', 'get', '-type', 'text/uri-list')
            files = data.split('\n')
            for f in files:
                f = f.strip()
                if f.startswith('file://'):
                    path = f[7:]
                    # Corregir encoding de URL
                    import urllib.parse
                    path = urllib.parse.unquote(path)
                    
                    if os.path.isfile(path):
                        ext = path.lower().split('.')[-1]
                        if ext in ['mp4', 'avi', 'mov', 'mkv', 'webm']:
                            self._add_media(path, 'video')
                        elif ext in ['mp3', 'wav', 'ogg', 'flac']:
                            self._add_media(path, 'audio')
                        elif ext in ['jpg', 'jpeg', 'png', 'bmp', 'gif']:
                            self._add_media(path, 'image')
        except:
            pass


class ExportDialog(tk.Toplevel):
    """Diálogo de exportación"""
    
    def __init__(self, parent, timeline_data, exporter):
        super().__init__(parent)
        
        self.timeline_data = timeline_data
        self.exporter = exporter
        self.output_path = None
        
        self.title("Exportar Video - ClipForge")
        self.geometry("480x520")
        self.configure(bg=COLORS['bg_medium'])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self._build_ui()
    
    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=COLORS['accent_primary'], height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="⬆ Exportar Video",
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['title']
        ).pack(side='left', padx=15, pady=12)
        
        content = tk.Frame(self, bg=COLORS['bg_medium'])
        content.pack(fill='both', expand=True, padx=20, pady=15)
        
        # Preset
        tk.Label(
            content,
            text="📊 Calidad de exportación:",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            font=FONTS['subtitle']
        ).pack(anchor='w', pady=(0, 5))
        
        self.preset_var = tk.StringVar(value='web_720p')
        
        presets = [
            ('fast_preview', '⚡ Vista Previa Rápida (480p)', 
             'Rápido, menor calidad'),
            ('web_720p', '🌐 Web HD (720p)', 'Balanceado, recomendado'),
            ('web_1080p', '✨ Full HD (1080p)', 'Alta calidad, más lento'),
            ('mobile', '📱 Móvil Vertical (9:16)', 'Para Reels/TikTok/Shorts'),
            ('gif', '🎭 GIF Animado', 'Sin audio'),
        ]
        
        for value, label, desc in presets:
            frame = tk.Frame(
                content,
                bg=COLORS['bg_panel'],
                pady=4
            )
            frame.pack(fill='x', pady=2)
            
            rb = tk.Radiobutton(
                frame,
                text=label,
                value=value,
                variable=self.preset_var,
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['bg_panel'],
                activeforeground=COLORS['accent_primary'],
                selectcolor=COLORS['bg_medium'],
                font=FONTS['body'],
                cursor='hand2'
            )
            rb.pack(side='left', padx=8)
            
            tk.Label(
                frame,
                text=desc,
                bg=COLORS['bg_panel'],
                fg=COLORS['text_muted'],
                font=FONTS['small']
            ).pack(side='right', padx=8)
        
        tk.Frame(content, bg=COLORS['border'], height=1).pack(
            fill='x', pady=12
        )
        
        # Archivo de salida
        tk.Label(
            content,
            text="💾 Guardar como:",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            font=FONTS['subtitle']
        ).pack(anchor='w', pady=(0, 5))
        
        out_frame = tk.Frame(content, bg=COLORS['bg_medium'])
        out_frame.pack(fill='x')
        
        self.output_var = tk.StringVar(
            value=str(Path.home() / 'Videos' / 'clipforge_output.mp4')
        )
        
        tk.Entry(
            out_frame,
            textvariable=self.output_var,
            bg=COLORS['bg_light'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['accent_primary'],
            relief='flat',
            font=FONTS['small'],
            pady=6
        ).pack(side='left', fill='x', expand=True, padx=(0, 4))
        
        tk.Button(
            out_frame,
            text="📁",
            command=self._choose_output,
            bg=COLORS['button_dark'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=8, pady=4,
            cursor='hand2'
        ).pack(side='right')
        
        # Progreso
        tk.Frame(content, bg=COLORS['border'], height=1).pack(
            fill='x', pady=12
        )
        
        self.progress_var = tk.IntVar(value=0)
        self.progress_label = tk.Label(
            content,
            text="Listo para exportar",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_muted'],
            font=FONTS['small']
        )
        self.progress_label.pack(anchor='w')
        
        self.progress_bar = ttk.Progressbar(
            content,
            variable=self.progress_var,
            maximum=100,
            length=400
        )
        self.progress_bar.pack(fill='x', pady=4)
        
        # Botones
        btn_frame = tk.Frame(content, bg=COLORS['bg_medium'])
        btn_frame.pack(fill='x', pady=12)
        
        self.export_btn = tk.Button(
            btn_frame,
            text="⬆ EXPORTAR",
            command=self._start_export,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=20, pady=8,
            font=FONTS['title'],
            cursor='hand2'
        )
        self.export_btn.pack(side='left', expand=True, fill='x', padx=(0, 4))
        
        tk.Button(
            btn_frame,
            text="✕ Cancelar",
            command=self.destroy,
            bg=COLORS['button_dark'],
            fg=COLORS['text_secondary'],
            activebackground=COLORS['hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=8,
            font=FONTS['body'],
            cursor='hand2'
        ).pack(side='right')
    
    def _choose_output(self):
        preset = self.preset_var.get()
        ext = '.gif' if preset == 'gif' else '.mp4'
        
        path = filedialog.asksaveasfilename(
            title="Guardar video como",
            defaultextension=ext,
            filetypes=[
                ('Video MP4', '*.mp4'),
                ('GIF', '*.gif'),
                ('Video AVI', '*.avi')
            ],
            initialdir=str(Path.home() / 'Videos')
        )
        if path:
            self.output_var.set(path)
    
    def _start_export(self):
        output = self.output_var.get()
        if not output:
            messagebox.showwarning("Error", "Selecciona un archivo de salida")
            return
        
        self.export_btn.config(state='disabled', text="⏳ Exportando...")
        
        def on_progress(pct):
            self.progress_var.set(pct)
            self.progress_label.config(
                text=f"Exportando... {pct}%",
                fg=COLORS['accent_primary']
            )
        
        def on_complete(success, path):
            if success:
                self.progress_var.set(100)
                self.progress_label.config(
                    text=f"✓ Completado: {os.path.basename(path)}",
                    fg=COLORS['accent_green']
                )
                self.export_btn.config(
                    state='normal',
                    text="✓ ¡Listo!",
                    bg=COLORS['accent_green']
                )
                messagebox.showinfo(
                    "¡Exportado!",
                    f"Video exportado exitosamente:\n{path}"
                )
            else:
                self.progress_label.config(
                    text=f"✕ Error: {path}",
                    fg='#FF4444'
                )
                self.export_btn.config(
                    state='normal',
                    text="⬆ Reintentar"
                )
        
        self.exporter.export(
            self.timeline_data,
            output,
            self.preset_var.get(),
            on_progress,
            on_complete
        )
class MainWindow(tk.Tk):
    """Ventana principal de ClipForge"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana
        self.title("ClipForge ⚒ - Editor de Video")
        self.geometry("1280x800")
        self.minsize(900, 600)
        self.configure(bg=COLORS['bg_dark'])
        
        # Optimizaciones para hardware limitado
        self.option_add('*tearOff', False)
        
        # Motores
        self.video_engine = VideoEngine()
        self.exporter = VideoExporter()
        
        # Estado
        self.project_modified = False
        self.project_path = None
        
        # Configurar tema
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._apply_styles()
        
        # Cargar logo
        self._load_logo()
        
        # Construir UI
        self._build_menu()
        self._build_toolbar()
        self._build_main_layout()
        self._build_status_bar()
        
        # Bindings de teclado
        self._bind_shortcuts()
        
        # Protocolo de cierre
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        print("✓ ClipForge iniciado correctamente")
    
    def _apply_styles(self):
        """Aplica estilos globales"""
        style_config = apply_dark_theme(self)
        
        for style_name, config in style_config.items():
            try:
                self.style.configure(style_name, **config)
            except:
                pass
        
        # Notebook tabs
        self.style.configure(
            'TNotebook.Tab',
            background=COLORS['bg_light'],
            foreground=COLORS['text_secondary'],
            padding=[10, 4]
        )
        self.style.map(
            'TNotebook.Tab',
            background=[('selected', COLORS['bg_medium'])],
            foreground=[('selected', COLORS['accent_primary'])]
        )
        
        # Progressbar
        self.style.configure(
            'TProgressbar',
            background=COLORS['accent_primary'],
            troughcolor=COLORS['slider_bg']
        )
    
    def _load_logo(self):
        """Carga el logo de la app"""
        try:
            logo_path = Path(__file__).parent.parent / 'assets' / 'logo.png'
            if logo_path.exists():
                logo = Image.open(str(logo_path))
                logo = logo.resize((32, 32), Image.LANCZOS)
                self._logo_photo = ImageTk.PhotoImage(logo)
                self.iconphoto(True, self._logo_photo)
        except Exception as e:
            print(f"Logo no disponible: {e}")
    
    def _build_menu(self):
        """Construye la barra de menú"""
        menubar = tk.Menu(
            self,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['accent_primary'],
            activeforeground=COLORS['text_primary'],
            borderwidth=0
        )
        
        # Menú Archivo
        file_menu = tk.Menu(
            menubar, tearoff=0,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['accent_primary'],
            activeforeground=COLORS['text_primary']
        )
        file_menu.add_command(
            label="📄 Nuevo proyecto",
            command=self._new_project,
            accelerator="Ctrl+N"
        )
        file_menu.add_command(
            label="📂 Abrir proyecto",
            command=self._open_project,
            accelerator="Ctrl+O"
        )
        file_menu.add_command(
            label="💾 Guardar proyecto",
            command=self._save_project,
            accelerator="Ctrl+S"
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="📁 Importar Video...",
            command=lambda: self.media_browser._import_video()
        )
        file_menu.add_command(
            label="📁 Importar Audio...",
            command=lambda: self.media_browser._import_audio()
        )
        file_menu.add_command(
            label="📁 Importar Imagen...",
            command=lambda: self.media_browser._import_image()
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="⬆ Exportar...",
            command=self._open_export,
            accelerator="Ctrl+E"
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="✕ Salir",
            command=self._on_close,
            accelerator="Ctrl+Q"
        )
        menubar.add_cascade(label="Archivo", menu=file_menu)
        
        # Menú Editar
        edit_menu = tk.Menu(
            menubar, tearoff=0,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['accent_primary'],
            activeforeground=COLORS['text_primary']
        )
        edit_menu.add_command(
            label="↩ Deshacer",
            command=self._undo,
            accelerator="Ctrl+Z"
        )
        edit_menu.add_command(
            label="↪ Rehacer",
            command=self._redo,
            accelerator="Ctrl+Y"
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="✂ Cortar clip",
            command=self._cut_clip,
            accelerator="Ctrl+X"
        )
        edit_menu.add_command(
            label="📋 Copiar clip",
            command=self._copy_clip,
            accelerator="Ctrl+C"
        )
        edit_menu.add_command(
            label="📌 Pegar",
            command=self._paste_clip,
            accelerator="Ctrl+V"
        )
        edit_menu.add_separator()
        edit_menu.add_command(
            label="🗑 Eliminar selección",
            command=self._delete_clip,
            accelerator="Delete"
        )
        menubar.add_cascade(label="Editar", menu=edit_menu)
        
        # Menú Ver
        view_menu = tk.Menu(
            menubar, tearoff=0,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['accent_primary'],
            activeforeground=COLORS['text_primary']
        )
        view_menu.add_command(
            label="🔍 Zoom + Timeline",
            command=lambda: self.timeline._zoom_in(),
            accelerator="Ctrl+="
        )
        view_menu.add_command(
            label="🔍 Zoom - Timeline",
            command=lambda: self.timeline._zoom_out(),
            accelerator="Ctrl+-"
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="▶ Reproducir/Pausar",
            command=lambda: self.preview._toggle_play(),
            accelerator="Espacio"
        )
        menubar.add_cascade(label="Ver", menu=view_menu)
        
        # Menú Ayuda
        help_menu = tk.Menu(
            menubar, tearoff=0,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['accent_primary'],
            activeforeground=COLORS['text_primary']
        )
        help_menu.add_command(
            label="📖 Atajos de teclado",
            command=self._show_shortcuts
        )
        help_menu.add_command(
            label="ℹ Acerca de ClipForge",
            command=self._show_about
        )
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        
        self.config(menu=menubar)
    
    def _build_toolbar(self):
        """Construye la barra de herramientas"""
        toolbar = tk.Frame(
            self,
            bg=COLORS['bg_medium'],
            height=48,
            relief='flat'
        )
        toolbar.pack(fill='x', side='top')
        toolbar.pack_propagate(False)
        
        # Logo y nombre
        logo_frame = tk.Frame(toolbar, bg=COLORS['accent_primary'])
        logo_frame.pack(side='left', fill='y')
        
        tk.Label(
            logo_frame,
            text=" ⚒ ClipForge ",
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            font=('Ubuntu', 13, 'bold')
        ).pack(side='left', padx=8, pady=10)
        
        tk.Frame(toolbar, bg=COLORS['border'], width=1).pack(
            side='left', fill='y'
        )
        
        # Herramientas principales
        tools = [
            ('📄', self._new_project, 'Nuevo (Ctrl+N)'),
            ('📂', self._open_project, 'Abrir (Ctrl+O)'),
            ('💾', self._save_project, 'Guardar (Ctrl+S)'),
        ]
        
        for text, cmd, tip in tools:
            btn = tk.Button(
                toolbar, text=text,
                command=cmd,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['hover'],
                activeforeground=COLORS['text_primary'],
                relief='flat',
                padx=10, pady=8,
                font=('Ubuntu', 13),
                cursor='hand2',
                borderwidth=0
            )
            btn.pack(side='left')
        
        tk.Frame(toolbar, bg=COLORS['border'], width=1).pack(
            side='left', fill='y', pady=8
        )
        
        # Controles de deshacer
        for text, cmd in [('↩', self._undo), ('↪', self._redo)]:
            tk.Button(
                toolbar, text=text,
                command=cmd,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['hover'],
                activeforeground=COLORS['text_primary'],
                relief='flat',
                padx=10, pady=8,
                font=('Ubuntu', 13),
                cursor='hand2',
                borderwidth=0
            ).pack(side='left')
        
        tk.Frame(toolbar, bg=COLORS['border'], width=1).pack(
            side='left', fill='y', pady=8
        )
        
        # Herramientas de edición
        for text, cmd in [
            ('✂', lambda: self.timeline._split_at_playhead()),
            ('🗑', lambda: self.timeline._delete_selected()),
        ]:
            tk.Button(
                toolbar, text=text,
                command=cmd,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['hover'],
                activeforeground=COLORS['text_primary'],
                relief='flat',
                padx=10, pady=8,
                font=('Ubuntu', 13),
                cursor='hand2',
                borderwidth=0
            ).pack(side='left')
        
        # Botón exportar (derecha)
        tk.Button(
            toolbar,
            text="⬆ EXPORTAR",
            command=self._open_export,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=16, pady=8,
            font=FONTS['subtitle'],
            cursor='hand2',
            borderwidth=0
        ).pack(side='right', padx=10)
        
        # Indicador de uso de CPU/Memoria (simple)
        self.perf_label = tk.Label(
            toolbar,
            text="CPU: -- | RAM: --",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_muted'],
            font=FONTS['small']
        )
        self.perf_label.pack(side='right', padx=10)
        self._update_perf()
    
    def _update_perf(self):
        """Actualiza indicadores de rendimiento"""
        def get_stats():
            try:
                import subprocess
                cpu = subprocess.check_output(
                    ['bash', '-c', "top -bn1 | grep 'Cpu(s)' | awk '{print $2}'"],
                    timeout=2
                ).decode().strip()
                
                mem = subprocess.check_output(
                    ['bash', '-c', "free -m | awk 'NR==2{printf \"%.0f%%\", $3*100/$2}'"],
                    timeout=2
                ).decode().strip()
                
                self.after(0, lambda: self.perf_label.config(
                    text=f"CPU: {cpu}% | RAM: {mem}"
                ))
            except:
                pass
        
        thread = threading.Thread(target=get_stats)
        thread.daemon = True
        thread.start()
        
        self.after(5000, self._update_perf)  # Actualizar cada 5s
    
    def _build_main_layout(self):
        """Construye el layout principal con paneles"""
        # Panel principal
        main_pane = tk.PanedWindow(
            self,
            orient='horizontal',
            bg=COLORS['bg_dark'],
            sashwidth=4,
            sashrelief='flat',
            sashpad=0
        )
        main_pane.pack(fill='both', expand=True)
        
        # === Panel izquierdo: Media Browser ===
        self.media_browser = MediaBrowser(
            main_pane,
            on_add_to_timeline=self._add_to_timeline
        )
        main_pane.add(self.media_browser, minsize=200, width=220)
        
        # === Panel central ===
        center_pane = tk.PanedWindow(
            main_pane,
            orient='vertical',
            bg=COLORS['bg_dark'],
            sashwidth=4,
            sashrelief='flat'
        )
        main_pane.add(center_pane, minsize=500)
        
        # Preview arriba
        self.preview = VideoPreview(center_pane)
        center_pane.add(self.preview, minsize=200, height=320)
        
        # Timeline abajo
        self.timeline = Timeline(
            center_pane,
            on_select_callback=self._on_item_selected,
            on_playhead_move=self._on_playhead_move
        )
        center_pane.add(self.timeline, minsize=150, height=250)
        
        # Conectar referencias
        self.preview.timeline_ref = self.timeline
        self.preview.video_engine = self.video_engine
        
        # === Panel derecho: Propiedades ===
        self.properties = PropertiesPanel(
            main_pane,
            on_apply_filter=self._apply_filter
        )
        main_pane.add(self.properties, minsize=220, width=250)
    
    def _build_status_bar(self):
        """Construye la barra de estado"""
        status_bar = tk.Frame(
            self,
            bg=COLORS['bg_panel'],
            height=24
        )
        status_bar.pack(fill='x', side='bottom')
        status_bar.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_bar,
            text="✓ ClipForge listo",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=FONTS['small'],
            anchor='w'
        )
        self.status_label.pack(side='left', padx=8)
        
        # Versión
        tk.Label(
            status_bar,
            text="v1.0.0 | Linux Mint Edition",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=FONTS['small']
        ).pack(side='right', padx=8)
        
        # Separador
        tk.Frame(
            status_bar,
            bg=COLORS['border'],
            width=1
        ).pack(side='right', fill='y')
        
        # Clips en timeline
        self.clips_label = tk.Label(
            status_bar,
            text="0 clips",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_muted'],
            font=FONTS['small']
        )
        self.clips_label.pack(side='right', padx=8)
    
    def _bind_shortcuts(self):
        """Atajos de teclado"""
        self.bind('<Control-n>', lambda e: self._new_project())
        self.bind('<Control-o>', lambda e: self._open_project())
        self.bind('<Control-s>', lambda e: self._save_project())
        self.bind('<Control-e>', lambda e: self._open_export())
        self.bind('<Control-z>', lambda e: self._undo())
        self.bind('<Control-y>', lambda e: self._redo())
        self.bind('<Control-q>', lambda e: self._on_close())
        self.bind('<space>', lambda e: self.preview._toggle_play())
        self.bind('<Delete>', lambda e: self.timeline._delete_selected())
        self.bind('<Control-equal>', lambda e: self.timeline._zoom_in())
        self.bind('<Control-minus>', lambda e: self.timeline._zoom_out())
        self.bind('<Left>', lambda e: self.preview._seek(-1))
        self.bind('<Right>', lambda e: self.preview._seek(1))
        self.bind('<Control-Left>', lambda e: self.preview._seek(-5))
        self.bind('<Control-Right>', lambda e: self.preview._seek(5))
    
    # ===== CALLBACKS =====
    
    def _add_to_timeline(self, filepath, media_type):
        """Agrega un archivo al timeline"""
        self.set_status(f"Cargando {os.path.basename(filepath)}...")
        
        def load():
            info = self.video_engine.get_video_info(filepath)
            duration = 5.0  # Default para imágenes
            
            if info:
                duration = info.get('duration', 5.0)
            
            # Determinar track según tipo
            track_map = {'video': 0, 'audio': 2, 'image': 4}
            track = track_map.get(media_type, 0)
            
            item = TimelineItem(
                media_type,
                filepath,
                duration=duration,
                track=track
            )
            item.name = os.path.basename(filepath)
            
            # Cargar thumbnail en background
            if media_type in ['video', 'image']:
                thumb_path = self.video_engine.extract_thumbnail(filepath)
                if thumb_path:
                    try:
                        item.thumbnail = Image.open(thumb_path)
                    except:
                        pass
            
            self.after(0, lambda: self._finish_add_to_timeline(item, filepath, info))
        
        thread = threading.Thread(target=load)
        thread.daemon = True
        thread.start()
    
    def _finish_add_to_timeline(self, item, filepath, info):
        """Termina de agregar item al timeline (en hilo principal)"""
        self.timeline.add_item(item)
        
        # Actualizar preview si es el primer item
        if len(self.timeline.items) == 1 and info:
            self.preview.set_video(filepath, info)
        
        num_clips = len(self.timeline.items)
        self.clips_label.config(text=f"{num_clips} clips")
        self.set_status(f"✓ {item.name} agregado al timeline")
        self.project_modified = True
    
    def _on_item_selected(self, item):
        """Callback cuando se selecciona un item en el timeline"""
        self.properties.update_item(item)
        
        if item and item.type in ['video', 'image']:
            # Cargar preview del clip seleccionado
            def load_preview():
                info = self.video_engine.get_video_info(item.filepath)
                if info:
                    self.after(0, lambda: self.preview.set_video(
                        item.filepath, info
                    ))
            
            thread = threading.Thread(target=load_preview)
            thread.daemon = True
            thread.start()
        
        if item:
            self.set_status(f"Seleccionado: {item.name}")
        else:
            self.set_status("✓ ClipForge listo")
    
    def _on_playhead_move(self, position):
        """Callback cuando se mueve el playhead"""
        self.preview.current_time = position
        self.preview._update_ui()
    
    def _apply_filter(self, item, filters):
        """Aplica filtros a un clip"""
        if not item:
            return
        
        self.set_status(f"Aplicando efectos a {item.name}...")
        
        # Si es crop, aplicar crop
        if 'crop' in filters and filters['crop'] != 'original':
            output = str(
                Path.home() / '.clipforge' / 'processed' / 
                f"crop_{hash(item.filepath)}.mp4"
            )
            Path(output).parent.mkdir(parents=True, exist_ok=True)
            
            from core.video_engine import VideoEngine
            ve = VideoEngine()
            ve.crop_aspect_ratio(
                item.filepath, output, filters['crop'],
                callback=lambda ok: (
                    self.set_status(
                        f"✓ Crop aplicado" if ok 
                        else "✕ Error en crop"
                    )
                )
            )
        else:
            self.set_status(f"✓ Efectos configurados para {item.name}")
    
    # ===== PROYECTO =====
    
    def _new_project(self):
        """Crea un nuevo proyecto"""
        if self.project_modified:
            if not messagebox.askyesno(
                "Nuevo proyecto",
                "¿Descartar cambios actuales?"
            ):
                return
        
        self.timeline.items.clear()
        self.timeline.selected_item = None
        self.timeline.playhead_pos = 0
        self.timeline.total_duration = 60
        self.timeline._draw_timeline()
        self.preview._show_placeholder()
        self.preview.current_time = 0
        self.preview.total_time = 0
        self.preview._update_ui()
        self.project_modified = False
        self.project_path = None
        self.title("ClipForge ⚒ - Editor de Video")
        self.clips_label.config(text="0 clips")
        self.set_status("✓ Nuevo proyecto creado")
    
    def _open_project(self):
        """Abre un proyecto guardado"""
        path = filedialog.askopenfilename(
            title="Abrir proyecto ClipForge",
            filetypes=[("ClipForge Project", "*.cfp"), ("Todos", "*.*")]
        )
        if path:
            self._load_project(path)
    
    def _load_project(self, path):
        """Carga un proyecto desde archivo"""
        import json
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            
            self._new_project()
            
            for item_data in data.get('items', []):
                if os.path.exists(item_data['filepath']):
                    item = TimelineItem(
                        item_data['type'],
                        item_data['filepath'],
                        item_data['start_time'],
                        item_data['duration'],
                        item_data['track'],
                        item_data.get('trim_start', 0),
                        item_data.get('transition', 'none')
                    )
                    item.name = item_data.get('name', 
                                             os.path.basename(item_data['filepath']))
                    self.timeline.add_item(item)
            
            self.project_path = path
            self.project_modified = False
            self.title(f"ClipForge ⚒ - {os.path.basename(path)}")
            self.set_status(f"✓ Proyecto cargado: {os.path.basename(path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el proyecto:\n{e}")
    
    def _save_project(self):
        """Guarda el proyecto"""
        if not self.project_path:
            path = filedialog.asksaveasfilename(
                title="Guardar proyecto",
                defaultextension=".cfp",
                filetypes=[("ClipForge Project", "*.cfp")]
            )
            if not path:
                return
            self.project_path = path
        
        import json
        data = {
            'version': '1.0',
            'items': [
                {
                    'type': item.type,
                    'filepath': item.filepath,
                    'start_time': item.start_time,
                    'duration': item.duration,
                    'track': item.track,
                    'trim_start': item.trim_start,
                    'transition': item.transition,
                    'name': item.name
                }
                for item in self.timeline.items
            ]
        }
        
        try:
            with open(self.project_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            self.project_modified = False
            self.title(
                f"ClipForge ⚒ - {os.path.basename(self.project_path)}"
            )
            self.set_status(
                f"✓ Guardado: {os.path.basename(self.project_path)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{e}")
    
    def _open_export(self):
        """Abre el diálogo de exportación"""
        if not self.timeline.items:
            messagebox.showwarning(
                "Sin contenido",
                "Agrega clips al timeline antes de exportar"
            )
            return
        
        timeline_data = self.timeline.get_timeline_data()
        dialog = ExportDialog(self, timeline_data, self.exporter)
        self.wait_window(dialog)
    
    # ===== EDICIÓN =====
    
    def _undo(self):
        self.set_status("↩ Deshacer (próximamente)")
    
    def _redo(self):
        self.set_status("↪ Rehacer (próximamente)")
    
    def _cut_clip(self):
        if self.timeline.selected_item:
            self._clipboard = self.timeline.selected_item
            self.timeline._delete_selected()
    
    def _copy_clip(self):
        if self.timeline.selected_item:
            self._clipboard = self.timeline.selected_item
    
    def _paste_clip(self):
        if hasattr(self, '_clipboard') and self._clipboard:
            import copy
            new_item = copy.copy(self._clipboard)
            new_item.start_time = self.timeline.playhead_pos
            self.timeline.add_item(new_item)
    
    def _delete_clip(self):
        self.timeline._delete_selected()
    
    # ===== UTILIDADES =====
    
    def set_status(self, message):
        """Actualiza la barra de estado"""
        self.status_label.config(text=message)
        self.after(5000, lambda: self.status_label.config(
            text="✓ ClipForge listo"
        ))
    
    def _show_shortcuts(self):
        """Muestra los atajos de teclado"""
        dialog = tk.Toplevel(self)
        dialog.title("Atajos de Teclado")
        dialog.geometry("400x500")
        dialog.configure(bg=COLORS['bg_medium'])
        dialog.transient(self)
        
        tk.Label(
            dialog,
            text="⌨ Atajos de Teclado",
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_primary'],
            font=FONTS['title']
        ).pack(pady=15)
        
        shortcuts = [
            ("Ctrl+N", "Nuevo proyecto"),
            ("Ctrl+O", "Abrir proyecto"),
            ("Ctrl+S", "Guardar proyecto"),
            ("Ctrl+E", "Exportar"),
            ("Ctrl+Z", "Deshacer"),
            ("Ctrl+Y", "Rehacer"),
            ("Espacio", "Reproducir/Pausar"),
            ("Delete", "Eliminar clip"),
            ("Ctrl++", "Zoom in timeline"),
            ("Ctrl+-", "Zoom out timeline"),
            ("← →", "Retroceder/Avanzar 1s"),
            ("Ctrl+← →", "Retroceder/Avanzar 5s"),
        ]
        
        for key, desc in shortcuts:
            row = tk.Frame(dialog, bg=COLORS['bg_medium'])
            row.pack(fill='x', padx=20, pady=3)
            
            tk.Label(
                row, text=key,
                bg=COLORS['bg_panel'],
                fg=COLORS['accent_secondary'],
                font=FONTS['mono'],
                padx=8, pady=3,
                relief='flat'
            ).pack(side='left')
            
            tk.Label(
                row, text=desc,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                font=FONTS['body']
            ).pack(side='left', padx=10)
        
        tk.Button(
            dialog,
            text="Cerrar",
            command=dialog.destroy,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            relief='flat',
            padx=20, pady=6,
            cursor='hand2'
        ).pack(pady=15)
    
    def _show_about(self):
        """Muestra información de la app"""
        dialog = tk.Toplevel(self)
        dialog.title("Acerca de ClipForge")
        dialog.geometry("360x400")
        dialog.configure(bg=COLORS['bg_medium'])
        dialog.resizable(False, False)
        dialog.transient(self)
        
        # Header
        header = tk.Frame(dialog, bg=COLORS['accent_primary'], height=100)
        header.pack(fill='x')
        
        tk.Label(
            header,
            text="⚒",
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            font=('Ubuntu', 36)
        ).pack(pady=(15, 0))
        
        tk.Label(
            header,
            text="ClipForge",
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            font=('Ubuntu', 20, 'bold')
        ).pack()
        
        content = tk.Frame(dialog, bg=COLORS['bg_medium'])
        content.pack(fill='both', expand=True, padx=20, pady=20)
        
        for text, color in [
            ("Editor de Video para Linux Mint", COLORS['text_primary']),
            ("Versión 1.0.0", COLORS['text_secondary']),
            ("", COLORS['text_muted']),
            ("Optimizado para:", COLORS['text_secondary']),
            ("• Procesadores Pentium", COLORS['text_muted']),
            ("• 6GB RAM", COLORS['text_muted']),
            ("• Linux Mint 21+", COLORS['text_muted']),
            ("", COLORS['text_muted']),
            ("Tecnologías:", COLORS['text_secondary']),
            ("Python 3 + Tkinter + FFmpeg", COLORS['accent_secondary']),
        ]:
            tk.Label(
                content, text=text,
                bg=COLORS['bg_medium'],
                fg=color,
                font=FONTS['body']
            ).pack(anchor='w', pady=1)
        
        tk.Button(
            dialog,
            text="OK",
            command=dialog.destroy,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            relief='flat',
            padx=30, pady=6,
            cursor='hand2',
            font=FONTS['subtitle']
        ).pack(pady=10)
    
    def _on_close(self):
        """Maneja el cierre de la aplicación"""
        if self.project_modified:
            result = messagebox.askyesnocancel(
                "Salir",
                "Tienes cambios sin guardar.\n¿Guardar antes de salir?"
            )
            if result is True:
                self._save_project()
                self.quit()
            elif result is False:
                self.quit()
        else:
            self.quit()