COLORS = {
    'bg_dark': '#0F0F1A',
    'bg_medium': '#1A1A2E',
    'bg_light': '#16213E',
    'bg_panel': '#0D1B2A',
    'accent_primary': '#FF6B35',
    'accent_secondary': '#00D4FF',
    'accent_green': '#00FF88',
    'text_primary': '#FFFFFF',
    'text_secondary': '#B0B8C1',
    'text_muted': '#6B7280',
    'border': '#2D3748',
    'border_light': '#4A5568',
    'timeline_bg': '#111827',
    'timeline_track': '#1F2937',
    'timeline_video': '#FF6B35',
    'timeline_audio': '#00D4FF',
    'timeline_image': '#00FF88',
    'selection': '#FF6B35',
    'hover': '#2D3748',
    'button_primary': '#FF6B35',
    'button_hover': '#FF8C5A',
    'button_dark': '#1F2937',
    'slider_bg': '#374151',
    'slider_fg': '#FF6B35',
}

FONTS = {
    'title': ('Ubuntu', 12, 'bold'),
    'subtitle': ('Ubuntu', 10, 'bold'),
    'body': ('Ubuntu', 9),
    'small': ('Ubuntu', 8),
    'mono': ('Ubuntu Mono', 9),
    'icon': ('Ubuntu', 14),
}

# CSS-like styles para widgets
WIDGET_STYLES = """
    QMainWindow {
        background-color: #0F0F1A;
    }
    QPushButton {
        background-color: #1F2937;
        color: #FFFFFF;
        border: 1px solid #4A5568;
        border-radius: 4px;
        padding: 6px 12px;
        font-family: Ubuntu;
    }
    QPushButton:hover {
        background-color: #374151;
        border-color: #FF6B35;
    }
    QPushButton.primary {
        background-color: #FF6B35;
        border-color: #FF6B35;
    }
"""

def apply_dark_theme(root):
    """Aplica tema oscuro a la app tkinter"""
    root.configure(bg=COLORS['bg_dark'])
    
    style_config = {
        # Frames
        'TFrame': {'background': COLORS['bg_dark']},
        'Panel.TFrame': {'background': COLORS['bg_medium']},
        'Timeline.TFrame': {'background': COLORS['timeline_bg']},
        
        # Labels
        'TLabel': {
            'background': COLORS['bg_dark'],
            'foreground': COLORS['text_primary'],
            'font': FONTS['body']
        },
        'Title.TLabel': {
            'background': COLORS['bg_medium'],
            'foreground': COLORS['text_primary'],
            'font': FONTS['title']
        },
        'Muted.TLabel': {
            'background': COLORS['bg_dark'],
            'foreground': COLORS['text_muted'],
            'font': FONTS['small']
        },
        
        # Buttons
        'TButton': {
            'background': COLORS['button_dark'],
            'foreground': COLORS['text_primary'],
            'font': FONTS['body'],
            'borderwidth': 1,
            'relief': 'flat'
        },
        'Primary.TButton': {
            'background': COLORS['accent_primary'],
            'foreground': COLORS['text_primary'],
            'font': FONTS['subtitle'],
            'relief': 'flat'
        },
        'Accent.TButton': {
            'background': COLORS['accent_secondary'],
            'foreground': COLORS['bg_dark'],
            'font': FONTS['body'],
            'relief': 'flat'
        },
        
        # Entries
        'TEntry': {
            'fieldbackground': COLORS['bg_light'],
            'foreground': COLORS['text_primary'],
            'insertcolor': COLORS['accent_primary'],
            'borderwidth': 1
        },
        
        # Scale (sliders)
        'TScale': {
            'background': COLORS['bg_dark'],
            'troughcolor': COLORS['slider_bg'],
        },
        
        # Notebook (tabs)
        'TNotebook': {
            'background': COLORS['bg_medium'],
            'tabmargins': [2, 5, 2, 0]
        },
        'TNotebook.Tab': {
            'background': COLORS['bg_light'],
            'foreground': COLORS['text_secondary'],
            'padding': [8, 4],
            'font': FONTS['body']
        },
        
        # Combobox
        'TCombobox': {
            'fieldbackground': COLORS['bg_light'],
            'background': COLORS['bg_medium'],
            'foreground': COLORS['text_primary'],
            'selectbackground': COLORS['accent_primary'],
        },
        
        # Progressbar
        'TProgressbar': {
            'background': COLORS['accent_primary'],
            'troughcolor': COLORS['slider_bg'],
            'borderwidth': 0,
            'thickness': 8
        },
        
        # Scrollbar
        'TScrollbar': {
            'background': COLORS['bg_medium'],
            'troughcolor': COLORS['bg_dark'],
            'borderwidth': 0,
            'arrowcolor': COLORS['text_muted']
        },
        
        # Separator
        'TSeparator': {
            'background': COLORS['border']
        },
        
        # LabelFrame
        'TLabelframe': {
            'background': COLORS['bg_medium'],
            'bordercolor': COLORS['border'],
            'labelmargins': 4
        },
        'TLabelframe.Label': {
            'background': COLORS['bg_medium'],
            'foreground': COLORS['accent_secondary'],
            'font': FONTS['subtitle']
        }
    }
    
    return style_config