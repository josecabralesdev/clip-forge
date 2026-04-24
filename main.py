"""
ClipForge - Editor de Video para Linux Mint
Optimizado para Pentium + 6GB RAM
"""

import sys
import os
from pathlib import Path

# Asegurar que el directorio raíz está en el path
sys.path.insert(0, str(Path(__file__).parent))

def check_dependencies():
    """Verifica las dependencias necesarias"""
    missing = []
    
    # Verificar FFmpeg
    import subprocess
    result = subprocess.run(['which', 'ffmpeg'], capture_output=True)
    if result.returncode != 0:
        missing.append("ffmpeg (instalar: sudo apt install ffmpeg)")
    
    # Verificar Python packages
    packages = {
        'PIL': 'Pillow',
        'tkinter': 'python3-tk'
    }
    
    for module, package in packages.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(f"{package} (pip install {package})")
    
    return missing

def setup_directories():
    """Crea directorios necesarios"""
    dirs = [
        Path.home() / '.clipforge',
        Path.home() / '.clipforge' / 'cache',
        Path.home() / '.clipforge' / 'temp',
        Path.home() / '.clipforge' / 'processed',
        Path.home() / 'Videos' / 'ClipForge',
        Path(__file__).parent / 'assets'
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

def generate_logo_if_missing():
    """Genera el logo si no existe"""
    logo_path = Path(__file__).parent / 'assets' / 'logo.png'
    if not logo_path.exists():
        try:
            sys.path.insert(0, str(Path(__file__).parent))
            from generate_logo import create_clipforge_logo
            create_clipforge_logo()
        except Exception as e:
            print(f"No se pudo generar el logo: {e}")

def main():
    """Punto de entrada principal"""
    print("=" * 50)
    print("  ⚒  ClipForge v1.0.0")
    print("  Editor de Video para Linux Mint")
    print("=" * 50)
    
    # Verificar dependencias
    print("\n🔍 Verificando dependencias...")
    missing = check_dependencies()
    
    if missing:
        print("\n❌ Dependencias faltantes:")
        for dep in missing:
            print(f"   • {dep}")
        print("\nEjecuta: bash install.sh")
        sys.exit(1)
    
    print("✓ Todas las dependencias están disponibles")
    
    # Configurar directorios
    print("\n📁 Configurando directorios...")
    setup_directories()
    print("✓ Directorios configurados")
    
    # Generar logo si falta
    generate_logo_if_missing()
    
    # Optimizaciones para hardware limitado
    os.environ.setdefault('TK_SILENCE_DEPRECATION', '1')
    
    print("\n🚀 Iniciando ClipForge...")
    
    try:
        from ui.main_window import MainWindow
        
        app = MainWindow()
        
        # Centrar ventana
        app.update_idletasks()
        width = app.winfo_width()
        height = app.winfo_height()
        x = (app.winfo_screenwidth() // 2) - (width // 2)
        y = (app.winfo_screenheight() // 2) - (height // 2)
        app.geometry(f'{width}x{height}+{x}+{y}')
        
        print("✓ ¡ClipForge listo!")
        print("\nPara cerrar, usa Ctrl+Q o cierra la ventana\n")
        
        app.mainloop()
        
    except KeyboardInterrupt:
        print("\n\nClipForge cerrado por el usuario")
    except Exception as e:
        print(f"\n❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # Limpiar caché temporal al salir
        import shutil
        temp_dir = Path.home() / '.clipforge' / 'temp'
        try:
            shutil.rmtree(temp_dir)
            temp_dir.mkdir()
        except:
            pass
        print("✓ ClipForge cerrado limpiamente")

if __name__ == '__main__':
    main()