import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
import threading
from ui.styles import COLORS, FONTS


class TimelineItem:
    """Representa un item en el timeline"""
    def __init__(self, item_type, filepath, start_time=0, duration=5,
                 track=0, trim_start=0, transition='none'):
        self.type = item_type  # 'video', 'audio', 'image'
        self.filepath = filepath
        self.start_time = start_time
        self.duration = duration
        self.track = track
        self.trim_start = trim_start
        self.transition = transition
        self.name = filepath.split('/')[-1]
        self.thumbnail = None
        self.id = None  # Canvas item ID


class Timeline(tk.Frame):
    """Widget de Timeline interactivo"""
    
    def __init__(self, parent, on_select_callback=None, 
                 on_playhead_move=None, **kwargs):
        super().__init__(parent, bg=COLORS['timeline_bg'], **kwargs)
        
        self.on_select = on_select_callback
        self.on_playhead_move = on_playhead_move
        
        # Estado
        self.items = []
        self.selected_item = None
        self.zoom = 100  # pixels por segundo
        self.playhead_pos = 0
        self.total_duration = 60  # segundos
        self.is_dragging = False
        self.drag_start_x = 0
        self.drag_item = None
        
        # Tracks
        self.tracks = [
            {'name': 'V1', 'type': 'video', 'height': 60, 'color': COLORS['timeline_video']},
            {'name': 'V2', 'type': 'video', 'height': 60, 'color': '#FF8C5A'},
            {'name': 'A1', 'type': 'audio', 'height': 45, 'color': COLORS['timeline_audio']},
            {'name': 'A2', 'type': 'audio', 'height': 45, 'color': '#66E5FF'},
            {'name': 'IMG', 'type': 'image', 'height': 60, 'color': COLORS['timeline_image']},
        ]
        
        self.track_header_width = 60
        self.ruler_height = 30
        
        self._build_ui()
        self._bind_events()
    
    def _build_ui(self):
        """Construye la UI del timeline"""
        # Barra de herramientas del timeline
        toolbar = tk.Frame(self, bg=COLORS['bg_medium'], height=35)
        toolbar.pack(fill='x', side='top')
        toolbar.pack_propagate(False)
        
        # Zoom controls
        tk.Label(
            toolbar, text="🔍", 
            bg=COLORS['bg_medium'],
            fg=COLORS['text_secondary'],
            font=('Ubuntu', 10)
        ).pack(side='left', padx=5)
        
        self.zoom_var = tk.IntVar(value=100)
        zoom_scale = tk.Scale(
            toolbar,
            from_=30, to=300,
            orient='horizontal',
            variable=self.zoom_var,
            command=self._on_zoom_change,
            bg=COLORS['bg_medium'],
            fg=COLORS['text_primary'],
            troughcolor=COLORS['slider_bg'],
            activebackground=COLORS['accent_primary'],
            highlightthickness=0,
            length=120,
            showvalue=False
        )
        zoom_scale.pack(side='left', padx=2)
        
        self.zoom_label = tk.Label(
            toolbar, text="100%",
            bg=COLORS['bg_medium'],
            fg=COLORS['text_secondary'],
            font=FONTS['small']
        )
        self.zoom_label.pack(side='left')
        
        # Separador
        tk.Frame(toolbar, bg=COLORS['border'], width=1).pack(
            side='left', fill='y', padx=8, pady=4
        )
        
        # Botones de edición rápida
        for text, cmd, tip in [
            ('✂', self._split_at_playhead, 'Dividir'),
            ('🗑', self._delete_selected, 'Eliminar'),
            ('⬅', self._move_left, 'Mover izq.'),
            ('➡', self._move_right, 'Mover der.'),
        ]:
            btn = tk.Button(
                toolbar, text=text,
                command=cmd,
                bg=COLORS['button_dark'],
                fg=COLORS['text_primary'],
                activebackground=COLORS['hover'],
                activeforeground=COLORS['text_primary'],
                relief='flat',
                padx=8, pady=2,
                font=('Ubuntu', 11),
                cursor='hand2'
            )
            btn.pack(side='left', padx=2)
        
        # Panel principal del timeline
        main_frame = tk.Frame(self, bg=COLORS['timeline_bg'])
        main_frame.pack(fill='both', expand=True)
        
        # Headers de tracks (izquierda)
        self.header_frame = tk.Frame(
            main_frame, 
            bg=COLORS['bg_panel'],
            width=self.track_header_width
        )
        self.header_frame.pack(side='left', fill='y')
        self.header_frame.pack_propagate(False)
        
        # Espacio para el ruler
        tk.Frame(
            self.header_frame,
            bg=COLORS['bg_panel'],
            height=self.ruler_height
        ).pack(fill='x')
        
        # Labels de tracks
        for track in self.tracks:
            track_label = tk.Frame(
                self.header_frame,
                bg=COLORS['bg_panel'],
                height=track['height']
            )
            track_label.pack(fill='x')
            track_label.pack_propagate(False)
            
            # Indicador de color
            tk.Frame(
                track_label,
                bg=track['color'],
                width=4
            ).pack(side='left', fill='y')
            
            tk.Label(
                track_label,
                text=track['name'],
                bg=COLORS['bg_panel'],
                fg=COLORS['text_secondary'],
                font=FONTS['small']
            ).pack(side='left', padx=4, expand=True)
        
        # Frame del canvas con scrollbar
        canvas_frame = tk.Frame(main_frame, bg=COLORS['timeline_bg'])
        canvas_frame.pack(side='left', fill='both', expand=True)
        
        # Scrollbar horizontal
        self.h_scroll = tk.Scrollbar(
            canvas_frame, orient='horizontal',
            bg=COLORS['bg_medium'],
            troughcolor=COLORS['bg_dark'],
            activebackground=COLORS['accent_primary']
        )
        self.h_scroll.pack(side='bottom', fill='x')
        
        # Canvas principal
        self.canvas = tk.Canvas(
            canvas_frame,
            bg=COLORS['timeline_bg'],
            highlightthickness=0,
            xscrollcommand=self.h_scroll.set
        )
        self.canvas.pack(fill='both', expand=True)
        self.h_scroll.config(command=self.canvas.xview)
        
        # Calcular altura total
        total_height = self.ruler_height + sum(
            t['height'] for t in self.tracks
        )
        self.canvas_total_height = total_height
        
        self._draw_timeline()
    
    def _bind_events(self):
        """Enlaza eventos del canvas"""
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<B1-Motion>', self._on_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_release)
        self.canvas.bind('<Button-3>', self._on_right_click)
        self.canvas.bind('<Double-Button-1>', self._on_double_click)
        self.canvas.bind('<Configure>', self._on_resize)
        
        # Zoom con scroll del mouse
        self.canvas.bind('<Control-MouseWheel>', self._on_ctrl_scroll)
        self.canvas.bind('<Control-4>', lambda e: self._zoom_in())
        self.canvas.bind('<Control-5>', lambda e: self._zoom_out())
    
    def _draw_timeline(self):
        """Dibuja el timeline completo"""
        self.canvas.delete('all')
        
        canvas_width = max(
            self.canvas.winfo_width(),
            int(self.total_duration * self.zoom) + 200
        )
        
        # Configurar scroll region
        self.canvas.configure(
            scrollregion=(0, 0, canvas_width, self.canvas_total_height)
        )
        
        # Dibujar ruler (regla de tiempo)
        self._draw_ruler(canvas_width)
        
        # Dibujar tracks
        y_offset = self.ruler_height
        for i, track in enumerate(self.tracks):
            self._draw_track(i, y_offset, canvas_width, track)
            y_offset += track['height']
        
        # Dibujar items del timeline
        for item in self.items:
            self._draw_item(item)
        
        # Dibujar playhead
        self._draw_playhead()
    
    def _draw_ruler(self, width):
        """Dibuja la regla de tiempo"""
        # Fondo del ruler
        self.canvas.create_rectangle(
            0, 0, width, self.ruler_height,
            fill=COLORS['bg_panel'],
            outline=''
        )
        
        # Calcular intervalo de marcas
        if self.zoom >= 150:
            interval = 1  # 1 segundo
        elif self.zoom >= 50:
            interval = 5  # 5 segundos
        else:
            interval = 10  # 10 segundos
        
        # Dibujar marcas de tiempo
        t = 0
        while t <= self.total_duration + interval:
            x = int(t * self.zoom)
            
            # Línea principal
            self.canvas.create_line(
                x, self.ruler_height - 10,
                x, self.ruler_height,
                fill=COLORS['border_light']
            )
            
            # Texto del tiempo
            minutes = int(t) // 60
            seconds = int(t) % 60
            time_str = f"{minutes}:{seconds:02d}"
            
            self.canvas.create_text(
                x + 4, self.ruler_height // 2,
                text=time_str,
                fill=COLORS['text_muted'],
                font=FONTS['small'],
                anchor='w'
            )
            
            # Marcas intermedias
            if self.zoom >= 50 and interval >= 5:
                for sub in range(1, interval):
                    sub_x = int((t + sub) * self.zoom)
                    self.canvas.create_line(
                        sub_x, self.ruler_height - 5,
                        sub_x, self.ruler_height,
                        fill=COLORS['border']
                    )
            
            t += interval
    
    def _draw_track(self, index, y, width, track):
        """Dibuja el fondo de un track"""
        height = track['height']
        
        # Fondo alternado
        bg_color = COLORS['timeline_track'] if index % 2 == 0 else COLORS['timeline_bg']
        
        self.canvas.create_rectangle(
            0, y, width, y + height,
            fill=bg_color,
            outline=''
        )
        
        # Línea separadora
        self.canvas.create_line(
            0, y + height, width, y + height,
            fill=COLORS['border'],
            dash=(4, 4)
        )
        
        # Línea de cuadrícula vertical cada segundo
        if self.zoom >= 50:
            t = 0
            while t <= self.total_duration:
                x = int(t * self.zoom)
                self.canvas.create_line(
                    x, y, x, y + height,
                    fill=COLORS['border'],
                    stipple='gray25'
                )
                t += 5
    
    def _draw_item(self, item):
        """Dibuja un item en el canvas"""
        if item.track >= len(self.tracks):
            return
        
        track = self.tracks[item.track]
        x = int(item.start_time * self.zoom)
        y = self.ruler_height + sum(
            self.tracks[i]['height'] for i in range(item.track)
        )
        w = max(20, int(item.duration * self.zoom))
        h = track['height']
        
        color = track['color']
        
        is_selected = item == self.selected_item
        border_color = COLORS['text_primary'] if is_selected else color
        border_width = 2 if is_selected else 1
        
        # Sombra
        self.canvas.create_rectangle(
            x + 2, y + 2, x + w + 2, y + h - 2,
            fill='#000000',
            outline=''
        )
        
        # Cuerpo principal del clip
        item_id = self.canvas.create_rectangle(
            x, y + 2, x + w, y + h - 2,
            fill=color,
            outline=border_color,
            width=border_width
        )
        
        # Header del clip (barra superior)
        self.canvas.create_rectangle(
            x, y + 2, x + w, y + 18,
            fill=color,
            outline=''
        )
        
        # Thumbnail si es video/imagen
        if item.thumbnail and item.type in ['video', 'image']:
            try:
                thumb = item.thumbnail
                thumb_w = min(w - 4, 140)
                thumb_h = h - 22
                if thumb_w > 10 and thumb_h > 10:
                    thumb_resized = thumb.resize(
                        (thumb_w, thumb_h), 
                        Image.LANCZOS
                    )
                    photo = ImageTk.PhotoImage(thumb_resized)
                    self.canvas.create_image(
                        x + 2, y + 20,
                        image=photo,
                        anchor='nw'
                    )
                    # Guardar referencia para evitar GC
                    if not hasattr(self, '_thumbnails'):
                        self._thumbnails = {}
                    self._thumbnails[id(item)] = photo
            except:
                pass
        
        # Nombre del clip
        clip_name = item.name[:int(w/7)] if w > 50 else ''
        if clip_name:
            self.canvas.create_text(
                x + 4, y + 10,
                text=clip_name,
                fill=COLORS['text_primary'],
                font=FONTS['small'],
                anchor='w'
            )
        
        # Icono de tipo
        type_icons = {'video': '🎬', 'audio': '🎵', 'image': '🖼'}
        self.canvas.create_text(
            x + w - 12, y + 10,
            text=type_icons.get(item.type, ''),
            font=('Ubuntu', 8)
        )
        
        # Marcadores de trim (borde izquierdo y derecho)
        self.canvas.create_rectangle(
            x, y + 2, x + 4, y + h - 2,
            fill=COLORS['text_muted'],
            outline=''
        )
        self.canvas.create_rectangle(
            x + w - 4, y + 2, x + w, y + h - 2,
            fill=COLORS['text_muted'],
            outline=''
        )
        
        # Guardar ID en el item
        item.canvas_id = item_id
        
        # Tag para eventos
        self.canvas.addtag_withtag(f'item_{id(item)}', item_id)
    
    def _draw_playhead(self):
        """Dibuja el cabezal de reproducción"""
        x = int(self.playhead_pos * self.zoom)
        height = self.canvas_total_height
        
        # Línea del playhead
        self.canvas.create_line(
            x, 0, x, height,
            fill=COLORS['accent_primary'],
            width=2,
            tags='playhead'
        )
        
        # Cabezal triangular
        self.canvas.create_polygon(
            x - 8, 0,
            x + 8, 0,
            x, 12,
            fill=COLORS['accent_primary'],
            outline=COLORS['accent_primary'],
            tags='playhead'
        )
    
    def _on_click(self, event):
        """Maneja click en el canvas"""
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = event.y
        
        # Click en el ruler = mover playhead
        if canvas_y <= self.ruler_height:
            self.playhead_pos = max(0, canvas_x / self.zoom)
            self._draw_timeline()
            if self.on_playhead_move:
                self.on_playhead_move(self.playhead_pos)
            return
        
        # Buscar item clickeado
        clicked = None
        for item in self.items:
            track = self.tracks[item.track]
            ix = int(item.start_time * self.zoom)
            iy = self.ruler_height + sum(
                self.tracks[k]['height'] for k in range(item.track)
            )
            iw = int(item.duration * self.zoom)
            ih = track['height']
            
            if ix <= canvas_x <= ix + iw and iy <= canvas_y <= iy + ih:
                clicked = item
                break
        
        if clicked:
            self.selected_item = clicked
            self.is_dragging = True
            self.drag_start_x = canvas_x
            self.drag_item_start = clicked.start_time
            
            if self.on_select:
                self.on_select(clicked)
        else:
            self.selected_item = None
            if self.on_select:
                self.on_select(None)
        
        self._draw_timeline()
    
    def _on_drag(self, event):
        """Maneja arrastrado de items"""
        if not self.is_dragging or not self.selected_item:
            return
        
        canvas_x = self.canvas.canvasx(event.x)
        delta_x = canvas_x - self.drag_start_x
        delta_time = delta_x / self.zoom
        
        new_start = max(0, self.drag_item_start + delta_time)
        self.selected_item.start_time = new_start
        
        self._draw_timeline()
    
    def _on_release(self, event):
        """Finaliza el arrastrado"""
        self.is_dragging = False
        if self.selected_item:
            self._snap_to_grid(self.selected_item)
            self._draw_timeline()
    
    def _snap_to_grid(self, item, threshold=0.1):
        """Snapping al grid"""
        snapped = round(item.start_time * 10) / 10
        if abs(snapped - item.start_time) < threshold:
            item.start_time = snapped
    
    def _on_right_click(self, event):
        """Menú contextual"""
        canvas_x = self.canvas.canvasx(event.x)
        canvas_y = event.y
        
        menu = tk.Menu(self, tearoff=0, 
                       bg=COLORS['bg_medium'],
                       fg=COLORS['text_primary'],
                       activebackground=COLORS['accent_primary'],
                       activeforeground=COLORS['text_primary'],
                       bd=0)
        
        if self.selected_item:
            menu.add_command(
                label=f"✂ Dividir aquí",
                command=self._split_at_playhead
            )
            menu.add_command(
                label="🗑 Eliminar clip",
                command=self._delete_selected
            )
            menu.add_separator()
            menu.add_command(
                label="⚙ Propiedades",
                command=lambda: self.on_select(self.selected_item)
            )
        else:
            menu.add_command(
                label="📁 Agregar media aquí",
                command=lambda: print("Agregar media")
            )
        
        menu.post(event.x_root, event.y_root)
    
    def _on_double_click(self, event):
        """Doble click para editar propiedades"""
        if self.selected_item and self.on_select:
            self.on_select(self.selected_item)
    
    def _on_resize(self, event):
        """Redibuja al cambiar tamaño"""
        self._draw_timeline()
    
    def _on_zoom_change(self, value):
        """Actualiza el zoom"""
        self.zoom = int(float(value))
        self.zoom_label.config(text=f"{self.zoom}%")
        self._draw_timeline()
    
    def _on_ctrl_scroll(self, event):
        """Zoom con Ctrl+Scroll"""
        if event.delta > 0:
            self._zoom_in()
        else:
            self._zoom_out()
    
    def _zoom_in(self):
        self.zoom = min(300, self.zoom + 20)
        self.zoom_var.set(self.zoom)
        self._draw_timeline()
    
    def _zoom_out(self):
        self.zoom = max(30, self.zoom - 20)
        self.zoom_var.set(self.zoom)
        self._draw_timeline()
    
    def _split_at_playhead(self):
        """Divide el clip seleccionado en el playhead"""
        if not self.selected_item:
            return
        
        item = self.selected_item
        split_time = self.playhead_pos - item.start_time
        
        if 0 < split_time < item.duration:
            # Clip derecho (nuevo)
            new_item = TimelineItem(
                item.type,
                item.filepath,
                item.start_time + split_time,
                item.duration - split_time,
                item.track,
                item.trim_start + split_time
            )
            new_item.thumbnail = item.thumbnail
            new_item.name = item.name
            
            # Acortar clip izquierdo
            item.duration = split_time
            
            self.items.append(new_item)
            self._draw_timeline()
    
    def _delete_selected(self):
        """Elimina el item seleccionado"""
        if self.selected_item:
            self.items.remove(self.selected_item)
            self.selected_item = None
            self._draw_timeline()
            if self.on_select:
                self.on_select(None)
    
    def _move_left(self):
        """Mueve el item seleccionado a la izquierda"""
        if self.selected_item:
            self.selected_item.start_time = max(
                0, self.selected_item.start_time - 0.5
            )
            self._draw_timeline()
    
    def _move_right(self):
        """Mueve el item seleccionado a la derecha"""
        if self.selected_item:
            self.selected_item.start_time += 0.5
            self._draw_timeline()
    
    def add_item(self, item):
        """Agrega un item al timeline"""
        # Encontrar posición libre
        max_end = max(
            (i.start_time + i.duration for i in self.items 
             if i.track == item.track),
            default=0
        )
        if item.start_time == 0:
            item.start_time = max_end
        
        self.items.append(item)
        
        # Actualizar duración total
        end_time = item.start_time + item.duration
        if end_time > self.total_duration:
            self.total_duration = end_time + 10
        
        self._draw_timeline()
    
    def set_playhead(self, seconds):
        """Mueve el playhead a una posición"""
        self.playhead_pos = seconds
        self.canvas.delete('playhead')
        self._draw_playhead()
    
    def get_timeline_data(self):
        """Exporta los datos del timeline"""
        data = {
            'video_tracks': [],
            'audio_tracks': [],
            'total_duration': self.total_duration
        }
        
        for item in self.items:
            item_data = {
                'type': item.type,
                'filepath': item.filepath,
                'start_time': item.start_time,
                'duration': item.duration,
                'track': item.track,
                'trim_start': item.trim_start,
                'transition': item.transition
            }
            
            if item.type == 'audio':
                data['audio_tracks'].append(item_data)
            else:
                data['video_tracks'].append(item_data)
        
        # Ordenar por tiempo de inicio
        data['video_tracks'].sort(key=lambda x: x['start_time'])
        data['audio_tracks'].sort(key=lambda x: x['start_time'])
        
        return data