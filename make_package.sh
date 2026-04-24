#!/bin/bash
# make_package.sh
# Ejecuta este script para crear clipforge-1.0.0.tar.gz

VERSION="1.0.0"
NAME="clipforge-${VERSION}"
DEST="/tmp/${NAME}"

echo "🔨 Construyendo paquete ClipForge ${VERSION}..."

# Limpiar
rm -rf "$DEST" "/tmp/${NAME}.tar.gz"

# Crear estructura
mkdir -p "${DEST}"/{core,ui,utils,assets}

# ── Escribir todos los archivos inline ──────────────

# main.py
cat > "${DEST}/main.py" << 'PYEOF'
#!/usr/bin/env python3
import sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def check_deps():
    missing = []
    import subprocess
    if subprocess.run(['which','ffmpeg'],capture_output=True).returncode != 0:
        missing.append("ffmpeg")
    for mod in ['tkinter','PIL']:
        try: __import__(mod)
        except ImportError: missing.append(mod)
    return missing

def main():
    print("⚒ ClipForge v1.0.0 - Iniciando...")
    missing = check_deps()
    if missing:
        print(f"✗ Faltan dependencias: {missing}")
        print("Ejecuta: bash install.sh")
        sys.exit(1)
    Path.home().joinpath('.clipforge/cache').mkdir(parents=True,exist_ok=True)
    Path.home().joinpath('.clipforge/temp').mkdir(parents=True,exist_ok=True)
    try:
        from ui.main_window import MainWindow
        app = MainWindow()
        app.update_idletasks()
        w,h = app.winfo_width(), app.winfo_height()
        x = (app.winfo_screenwidth()//2)-(w//2)
        y = (app.winfo_screenheight()//2)-(h//2)
        app.geometry(f'{w}x{h}+{x}+{y}')
        app.mainloop()
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback; traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
PYEOF

# __init__.py para módulos
touch "${DEST}/core/__init__.py"
touch "${DEST}/ui/__init__.py"
touch "${DEST}/utils/__init__.py"

# requirements.txt
cat > "${DEST}/requirements.txt" << 'EOF'
Pillow>=9.0.0
ttkthemes>=3.2.2
numpy>=1.21.0
EOF

# README
cat > "${DEST}/README.txt" << 'EOF'
╔══════════════════════════════════════════╗
║       ⚒ ClipForge v1.0.0               ║
╚══════════════════════════════════════════╝

INSTALACIÓN RÁPIDA:
  chmod +x install.sh && bash install.sh

INICIAR:
  clipforge

DESINSTALAR:
  bash uninstall.sh
EOF

# uninstall.sh
cat > "${DEST}/uninstall.sh" << 'EOF'
#!/bin/bash
echo "Desinstalando ClipForge..."
rm -rf "$HOME/.local/share/clipforge"
rm -f  "$HOME/.local/bin/clipforge"
rm -f  "$HOME/.local/share/applications/clipforge.desktop"
read -p "¿Eliminar también caché y configuración? (s/N): " resp
if [[ "$resp" =~ ^[Ss]$ ]]; then
    rm -rf "$HOME/.clipforge"
    echo "✓ Caché eliminado"
fi
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "✓ ClipForge desinstalado correctamente"
EOF
chmod +x "${DEST}/uninstall.sh"

# Copiar archivos del proyecto actual
echo "📋 Copiando archivos del proyecto..."

FILES_TO_COPY=(
    "generate_logo.py"
    "core/video_engine.py"
    "core/effects.py"
    "core/exporter.py"
    "ui/styles.py"
    "ui/main_window.py"
    "ui/timeline.py"
    "ui/preview.py"
    "ui/properties_panel.py"
)

for f in "${FILES_TO_COPY[@]}"; do
    src_dir=$(dirname "$f")
    if [ -f "$f" ]; then
        mkdir -p "${DEST}/${src_dir}"
        cp "$f" "${DEST}/${f}"
        echo "  ✓ $f"
    else
        echo "  ⚠ Falta: $f (creando vacío)"
        mkdir -p "${DEST}/${src_dir}"
        echo "# Archivo pendiente" > "${DEST}/${f}"
    fi
done

# Mover al directorio del proyecto
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Crear el tar.gz
echo ""
echo "📦 Comprimiendo..."
cd /tmp
tar -czf "${NAME}.tar.gz" "${NAME}/"

# Mover al directorio original
mv "/tmp/${NAME}.tar.gz" "${SCRIPT_DIR}/"

SIZE=$(du -sh "${SCRIPT_DIR}/${NAME}.tar.gz" | cut -f1)

echo ""
echo "╔═══════════════════════════════════════════╗"
echo "║     ✓ Paquete creado exitosamente!        ║"
echo "╚═══════════════════════════════════════════╝"
echo ""
echo "  Archivo: ${NAME}.tar.gz"
echo "  Tamaño:  ${SIZE}"
echo "  Ruta:    ${SCRIPT_DIR}/${NAME}.tar.gz"
echo ""
echo "  Para instalar en otra máquina:"
echo "  ┌───────────────────────────────────────┐"
echo "  │ tar -xzf ${NAME}.tar.gz   │"
echo "  │ cd ${NAME}                │"
echo "  │ chmod +x install.sh                   │"
echo "  │ bash install.sh                       │"
echo "  └───────────────────────────────────────┘"
echo ""

# Limpiar
rm -rf "$DEST"