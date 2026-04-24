import tkinter as tk
from tkinter import ttk
from ui.styles import COLORS, FONTS
from core.effects import TransitionEffect, VideoFilter


class PropertiesPanel(tk.Frame):
    """Panel de propiedades del clip seleccionado"""
    
    def __init__(self, parent, on_apply_filter=None, **kwargs):
        super().__init__(parent, bg=COLORS['bg_medium'], **kwargs)
        
        self.on_apply_filter = on_apply_filter
        self.current_item = None
        self.transition_effect = TransitionEffect()
        self.video_filter = VideoFilter()
        
        self._build_ui()
    
    def _build_ui(self):
        """Construye el panel de propiedades"""
        # Header
        header = tk.Frame(self, bg=COLORS['bg_medium'], height=35)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="⚙ PROPIEDADES",
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_secondary'],
            font=FONTS['subtitle']
        ).pack(side='left', padx=10, pady=8)
        
        tk.Frame(self, bg=COLORS['border'], height=1).pack(fill='x')
        
        # Notebook con tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True, padx=4, pady=4)
        
        # Tab 1: Clip
        self.clip_tab = tk.Frame(self.notebook, bg=COLORS['bg_medium'])
        self.notebook.add(self.clip_tab, text=' Clip ')
        
        # Tab 2: Transiciones
        self.trans_tab = tk.Frame(self.notebook, bg=COLORS['bg_medium'])
        self.notebook.add(self.trans_tab, text=' Transiciones ')
        
        # Tab 3: Filtros
        self.filter_tab = tk.Frame(self.notebook, bg=COLORS['bg_medium'])
        self.notebook.add(self.filter_tab, text=' Filtros ')
        
        # Tab 4: Aspect Ratio
        self.crop_tab = tk.Frame(self.notebook, bg=COLORS['bg_medium'])
        self.notebook.add(self.crop_tab, text=' Recorte ')
        
        self._build_clip_tab()
        self._build_transitions_tab()
        self._build_filters_tab()
        self._build_crop_tab()
        
        # Panel por defecto (sin selección)
        self._show_no_selection()
    
    def _build_clip_tab(self):
        """Tab de propiedades del clip"""
        frame = tk.Frame(self.clip_tab, bg=COLORS['bg_medium'])
        frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        # Nombre del archivo
        self._add_label(frame, "📁 Archivo:")
        self.file_label = tk.Label(
            frame,
            text="—",
            bg=COLORS['bg_panel'],
            fg=COLORS['text_secondary'],
            font=FONTS['small'],
            wraplength=200,
            anchor='w',
            padx=8, pady=4
        )
        self.file_label.pack(fill='x', pady=(0, 8))
        
        # Duración
        dur_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        dur_frame.pack(fill='x', pady=2)
        
        self._add_label(dur_frame, "⏱ Duración:", side='left')
        self.dur_var = tk.StringVar(value="0.0")
        self.dur_entry = tk.Entry(
            dur_frame,
            textvariable=self.dur_var,
            bg=COLORS['bg_light'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['accent_primary'],
            relief='flat',
            width=8,
            font=FONTS['mono']
        )
        self.dur_entry.pack(side='right')
        self._add_label(dur_frame, "s", side='right')
        
        # Inicio en timeline
        start_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        start_frame.pack(fill='x', pady=2)
        
        self._add_label(start_frame, "▶ Inicio:", side='left')
        self.start_var = tk.StringVar(value="0.0")
        tk.Entry(
            start_frame,
            textvariable=self.start_var,
            bg=COLORS['bg_light'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['accent_primary'],
            relief='flat',
            width=8,
            font=FONTS['mono']
        ).pack(side='right')
        self._add_label(start_frame, "s", side='right')
        
        # Trim de inicio
        trim_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        trim_frame.pack(fill='x', pady=2)
        
        self._add_label(trim_frame, "✂ Trim inicio:", side='left')
        self.trim_var = tk.StringVar(value="0.0")
        tk.Entry(
            trim_frame,
            textvariable=self.trim_var,
            bg=COLORS['bg_light'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['accent_primary'],
            relief='flat',
            width=8,
            font=FONTS['mono']
        ).pack(side='right')
        self._add_label(trim_frame, "s", side='right')
        
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        # Velocidad
        self._add_label(frame, "⚡ Velocidad:")
        speed_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        speed_frame.pack(fill='x')
        
        self.speed_var = tk.DoubleVar(value=1.0)
        speed_scale = tk.Scale(
            speed_frame,
            from_=0.25, to=4.0,
            resolution=0.25,
            orient='horizontal',
            variable=self.speed_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            showvalue=False
        )
        speed_scale.pack(side='left', fill='x', expand=True)
        
        self.speed_label = tk.Label(
            speed_frame,
            text="1.0x",
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_primary'],
            font=FONTS['subtitle'],
            width=4
        )
        self.speed_label.pack(side='right')
        
        self.speed_var.trace('w', self._on_speed_change)
        
        # Opacidad
        self._add_label(frame, "👁 Opacidad:")
        opac_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        opac_frame.pack(fill='x')
        
        self.opacity_var = tk.IntVar(value=100)
        tk.Scale(
            opac_frame,
            from_=0, to=100,
            orient='horizontal',
            variable=self.opacity_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            showvalue=False
        ).pack(side='left', fill='x', expand=True)
        
        tk.Label(
            opac_frame,
            textvariable=self.opacity_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['accent_primary'],
            font=FONTS['subtitle'],
            width=4
        ).pack(side='right')
        
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        # Botón aplicar
        tk.Button(
            frame,
            text="✓ Aplicar cambios",
            command=self._apply_clip_changes,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=6,
            font=FONTS['subtitle'],
            cursor='hand2'
        ).pack(fill='x', pady=4)
    
    def _build_transitions_tab(self):
        """Tab de transiciones"""
        frame = tk.Frame(self.trans_tab, bg=COLORS['bg_medium'])
        frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        self._add_label(frame, "🎞 Transición de entrada:")
        
        self.transition_var = tk.StringVar(value='none')
        
        for key, name in TransitionEffect.TRANSITIONS.items():
            rb_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
            rb_frame.pack(fill='x', pady=1)
            
            rb = tk.Radiobutton(
                rb_frame,
                text=name,
                value=key,
                variable=self.transition_var,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['bg_medium'],
                activeforeground=COLORS['accent_primary'],
                selectcolor=COLORS['bg_panel'],
                font=FONTS['body'],
                cursor='hand2'
            )
            rb.pack(side='left', padx=4)
        
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        # Duración de transición
        dur_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
        dur_frame.pack(fill='x', pady=2)
        
        self._add_label(dur_frame, "⏱ Duración:", side='left')
        self.trans_dur_var = tk.DoubleVar(value=1.0)
        tk.Scale(
            frame,
            from_=0.1, to=3.0,
            resolution=0.1,
            orient='horizontal',
            variable=self.trans_dur_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            showvalue=True,
            label='segundos'
        ).pack(fill='x', pady=4)
        
        tk.Button(
            frame,
            text="✓ Aplicar transición",
            command=self._apply_transition,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=6,
            font=FONTS['subtitle'],
            cursor='hand2'
        ).pack(fill='x', pady=8)
    
    def _build_filters_tab(self):
        """Tab de filtros"""
        # Scrollable frame
        canvas = tk.Canvas(
            self.filter_tab,
            bg=COLORS['bg_medium'],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            self.filter_tab,
            orient='vertical',
            command=canvas.yview
        )
        
        scroll_frame = tk.Frame(canvas, bg=COLORS['bg_medium'])
        scroll_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(
                scrollregion=canvas.bbox('all')
            )
        )
        
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        
        frame = tk.Frame(scroll_frame, bg=COLORS['bg_medium'])
        frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        self.filter_vars = {}
        self.filter_sliders = {}
        
        filters_config = {
            'brightness': ('☀ Brillo', 0.5, 1.5, 1.0),
            'contrast': ('⬛ Contraste', 0.5, 2.0, 1.0),
            'saturation': ('🎨 Saturación', 0.0, 2.0, 1.0),
            'blur': ('🔵 Desenfoque', 0.0, 5.0, 0.0),
            'sharpen': ('💎 Nitidez', 0.0, 3.0, 0.0),
            'speed': ('⚡ Velocidad', 0.5, 3.0, 1.0),
        }
        
        for filter_key, (name, min_v, max_v, default) in filters_config.items():
            section = tk.Frame(frame, bg=COLORS['bg_panel'])
            section.pack(fill='x', pady=3)
            
            tk.Label(
                section,
                text=name,
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                font=FONTS['body'],
                padx=8, pady=4
            ).pack(anchor='w')
            
            slider_frame = tk.Frame(section, bg=COLORS['bg_panel'])
            slider_frame.pack(fill='x', padx=8, pady=4)
            
            var = tk.DoubleVar(value=default)
            self.filter_vars[filter_key] = var
            
            slider = tk.Scale(
                slider_frame,
                from_=min_v, to=max_v,
                resolution=0.05,
                orient='horizontal',
                variable=var,
                bg=COLORS['bg_panel'],
                fg=COLORS['text_primary'],
                troughcolor=COLORS['slider_bg'],
                activebackground=COLORS['accent_primary'],
                highlightthickness=0,
                showvalue=False
            )
            slider.pack(side='left', fill='x', expand=True)
            
            val_label = tk.Label(
                slider_frame,
                text=f"{default:.1f}",
                bg=COLORS['bg_panel'],
                fg=COLORS['accent_primary'],
                font=FONTS['mono'],
                width=5
            )
            val_label.pack(side='right')
            
            var.trace('w', lambda *args, k=filter_key, l=val_label, v=var:
                     l.config(text=f"{v.get():.1f}"))
            
            self.filter_sliders[filter_key] = slider
        
        # Filtros especiales (toggle)
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        self._add_label(frame, "🎭 Efectos de color:")
        
        self.grayscale_var = tk.BooleanVar()
        self.sepia_var = tk.BooleanVar()
        self.vignette_var = tk.BooleanVar()
        
        for text, var in [
            ("⚫ Escala de grises", self.grayscale_var),
            ("🟤 Sepia", self.sepia_var),
            ("⭕ Viñeta", self.vignette_var)
        ]:
            cb = tk.Checkbutton(
                frame, text=text,
                variable=var,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['bg_medium'],
                selectcolor=COLORS['bg_panel'],
                font=FONTS['body'],
                cursor='hand2'
            )
            cb.pack(anchor='w', pady=2)
        
        # Botón aplicar filtros
        tk.Button(
            frame,
            text="✓ Aplicar filtros",
            command=self._apply_filters,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=6,
            font=FONTS['subtitle'],
            cursor='hand2'
        ).pack(fill='x', pady=8)
        
        tk.Button(
            frame,
            text="↩ Restablecer",
            command=self._reset_filters,
            bg=COLORS['button_dark'],
            fg=COLORS['text_secondary'],
            activebackground=COLORS['hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=4,
            font=FONTS['body'],
            cursor='hand2'
        ).pack(fill='x')
    
    def _build_crop_tab(self):
        """Tab de recorte y aspect ratio"""
        frame = tk.Frame(self.crop_tab, bg=COLORS['bg_medium'])
        frame.pack(fill='both', expand=True, padx=8, pady=8)
        
        self._add_label(frame, "📐 Aspect Ratio:")
        
        self.aspect_var = tk.StringVar(value='original')
        
        ratios = [
            ('original', '📺 Original'),
            ('16:9', '🖥 16:9 (Widescreen)'),
            ('9:16', '📱 9:16 (Vertical/Reels)'),
            ('1:1', '⬜ 1:1 (Cuadrado)'),
            ('4:3', '📻 4:3 (Clásico)'),
            ('21:9', '🎬 21:9 (Cinemático)'),
            ('4:5', '📸 4:5 (Instagram)'),
        ]
        
        for value, label in ratios:
            btn_frame = tk.Frame(frame, bg=COLORS['bg_medium'])
            btn_frame.pack(fill='x', pady=1)
            
            is_selected = value == 'original'
            
            rb = tk.Radiobutton(
                btn_frame,
                text=label,
                value=value,
                variable=self.aspect_var,
                command=self._on_aspect_change,
                bg=COLORS['bg_medium'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['bg_medium'],
                activeforeground=COLORS['accent_primary'],
                selectcolor=COLORS['bg_panel'],
                font=FONTS['body'],
                cursor='hand2'
            )
            rb.pack(side='left', padx=8, pady=2)
        
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        # Preview del crop
        self._add_label(frame, "👁 Previsualización:")
        self.crop_preview = tk.Canvas(
            frame,
            bg='#000000',
            height=100,
            highlightthickness=1,
            highlightbackground=COLORS['border']
        )
        self.crop_preview.pack(fill='x', pady=4)
        self._draw_crop_preview('original')
        
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(
            fill='x', pady=8
        )
        
        # Posición del crop
        self._add_label(frame, "↔ Posición horizontal:")
        self.crop_h_var = tk.IntVar(value=50)
        tk.Scale(
            frame,
            from_=0, to=100,
            orient='horizontal',
            variable=self.crop_h_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            showvalue=False
        ).pack(fill='x')
        
        self._add_label(frame, "↕ Posición vertical:")
        self.crop_v_var = tk.IntVar(value=50)
        tk.Scale(
            frame,
            from_=0, to=100,
            orient='horizontal',
            variable=self.crop_v_var,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            showvalue=False
        ).pack(fill='x')
        
        # Botón aplicar crop
        tk.Button(
            frame,
            text="✂ Aplicar recorte",
            command=self._apply_crop,
            bg=COLORS['accent_primary'],
            fg=COLORS['text_primary'],
            activebackground=COLORS['button_hover'],
            activeforeground=COLORS['text_primary'],
            relief='flat',
            padx=12, pady=6,
            font=FONTS['subtitle'],
            cursor='hand2'
        ).pack(fill='x', pady=8)
    
    def _draw_crop_preview(self, ratio):
        """Dibuja preview del aspect ratio"""
        self.crop_preview.delete('all')
        w = self.crop_preview.winfo_width() or 200
        h = 100
        
        # Fondo
        self.crop_preview.create_rectangle(
            0, 0, w, h,
            fill='#000000', outline=''
        )
        
        # Área de crop
        ratios = {
            'original': (16, 9),
            '16:9': (16, 9),
            '9:16': (9, 16),
            '1:1': (1, 1),
            '4:3': (4, 3),
            '21:9': (21, 9),
            '4:5': (4, 5)
        }
        
        r = ratios.get(ratio, (16, 9))
        rw, rh = r
        
        # Calcular dimensiones del rectángulo de preview
        max_w = w - 20
        max_h = h - 20
        
        if rw / rh > max_w / max_h:
            rect_w = max_w
            rect_h = int(max_w * rh / rw)
        else:
            rect_h = max_h
            rect_w = int(max_h * rw / rh)
        
        x = (w - rect_w) // 2
        y = (h - rect_h) // 2
        
        # Zona recortada (oscura)
        self.crop_preview.create_rectangle(
            0, 0, w, h,
            fill='#1A1A1A', outline=''
        )
        
        # Zona activa
        self.crop_preview.create_rectangle(
            x, y, x + rect_w, y + rect_h,
            fill='#2A3A4A',
            outline=COLORS['accent_primary'],
            width=2
        )
        
        # Texto del ratio
        self.crop_preview.create_text(
            w // 2, h // 2,
            text=ratio,
            fill=COLORS['text_primary'],
            font=FONTS['subtitle']
        )
    
    def _on_aspect_change(self):
        """Actualiza preview al cambiar aspect ratio"""
        self._draw_crop_preview(self.aspect_var.get())
    
    def _on_speed_change(self, *args):
        speed = self.speed_var.get()
        self.speed_label.config(text=f"{speed:.2f}x")
    
    def _apply_clip_changes(self):
        """Aplica cambios al clip"""
        if not self.current_item:
            return
        
        try:
            self.current_item.duration = float(self.dur_var.get())
            self.current_item.start_time = float(self.start_var.get())
            self.current_item.trim_start = float(self.trim_var.get())
        except ValueError:
            pass
    
    def _apply_transition(self):
        """Aplica transición al clip"""
        if self.current_item:
            self.current_item.transition = self.transition_var.get()
    
    def _apply_filters(self):
        """Aplica filtros al clip"""
        if not self.current_item or not self.on_apply_filter:
            return
        
        filters = {
            key: var.get() 
            for key, var in self.filter_vars.items()
        }
        
        if self.grayscale_var.get():
            filters['grayscale'] = 1.0
        if self.sepia_var.get():
            filters['sepia'] = 1.0
        if self.vignette_var.get():
            filters['vignette'] = 1.0
        
        self.on_apply_filter(self.current_item, filters)
    
    def _apply_crop(self):
        """Aplica el crop al clip"""
        if not self.current_item or not self.on_apply_filter:
            return
        
        self.on_apply_filter(self.current_item, {
            'crop': self.aspect_var.get(),
            'crop_h': self.crop_h_var.get(),
            'crop_v': self.crop_v_var.get()
        })
    
    def _reset_filters(self):
        """Restablece todos los filtros"""
        defaults = {
            'brightness': 1.0,
            'contrast': 1.0,
            'saturation': 1.0,
            'blur': 0.0,
            'sharpen': 0.0,
            'speed': 1.0
        }
        for key, default in defaults.items():
            if key in self.filter_vars:
                self.filter_vars[key].set(default)
        
        self.grayscale_var.set(False)
        self.sepia_var.set(False)
        self.vignette_var.set(False)
    
    def update_item(self, item):
        """Actualiza el panel con los datos del item seleccionado"""
        self.current_item = item
        
        if item is None:
            self._show_no_selection()
            return
        
        self.file_label.config(text=item.name)
        self.dur_var.set(f"{item.duration:.2f}")
        self.start_var.set(f"{item.start_time:.2f}")
        self.trim_var.set(f"{item.trim_start:.2f}")
        self.transition_var.set(item.transition)
    
    def _show_no_selection(self):
        """Muestra mensaje de sin selección"""
        pass  # El panel sigue visible con valores por defecto
    
    def _add_label(self, parent, text, side=None, **kwargs):
        """Helper para agregar labels"""
        label = tk.Label(
            parent,
            text=text,
            bg=kwargs.get('bg', COLORS['bg_medium']),
            fg=COLORS['text_secondary'],
            font=FONTS['small'],
            anchor='w'
        )
        if side:
            label.pack(side=side, **{k: v for k, v in kwargs.items() 
                                     if k not in ['bg', 'fg']})
        else:
            label.pack(anchor='w', pady=(4, 0))
        return label