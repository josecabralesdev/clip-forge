#!/bin/bash
# install.sh

set -e  # Detener si hay error

# ─────────────────────────────────────────
#   COLORES PARA LA TERMINAL
# ─────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # Sin color

# ─────────────────────────────────────────
#   VARIABLES
# ─────────────────────────────────────────
APP_NAME="clipforge"
APP_VERSION="1.0.0"
INSTALL_DIR="$HOME/.local/share/clipforge"
BIN_LINK="$HOME/.local/bin/clipforge"
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$DESKTOP_DIR/clipforge.desktop"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/clipforge_install.log"

# ─────────────────────────────────────────
#   FUNCIONES HELPER
# ─────────────────────────────────────────
print_banner() {
    echo -e "${CYAN}"
    echo "  ╔═══════════════════════════════════════╗"
    echo "  ║        ⚒  ClipForge v${APP_VERSION}         ║"
    echo "  ║   Editor de Video para Linux Mint     ║"
    echo "  ╚═══════════════════════════════════════╝"
    echo -e "${NC}"
}

print_step() {
    echo -e "\n${BOLD}${BLUE}► $1${NC}"
}

print_ok() {
    echo -e "  ${GREEN}✓${NC} $1"
}

print_warn() {
    echo -e "  ${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "  ${RED}✗${NC} $1"
}

check_command() {
    command -v "$1" &>/dev/null
}

# ─────────────────────────────────────────
#   INICIO
# ─────────────────────────────────────────
clear
print_banner

echo -e "${BOLD}Instalando en:${NC} $INSTALL_DIR"
echo -e "${BOLD}Log en:${NC}       $LOG_FILE"
echo ""

# Redirigir errores al log
exec 2>>"$LOG_FILE"

# ─────────────────────────────────────────
#   PASO 1: VERIFICAR SISTEMA
# ─────────────────────────────────────────
print_step "Verificando sistema..."

# Verificar que es Linux
if [[ "$(uname -s)" != "Linux" ]]; then
    print_error "Este instalador es solo para Linux"
    exit 1
fi
print_ok "Sistema Linux detectado"

# Verificar distro (opcional, solo informativo)
if [ -f /etc/linuxmint/info ]; then
    MINT_VERSION=$(cat /etc/linuxmint/info | grep RELEASE | cut -d= -f2)
    print_ok "Linux Mint $MINT_VERSION detectado"
elif [ -f /etc/os-release ]; then
    DISTRO=$(grep PRETTY_NAME /etc/os-release | cut -d'"' -f2)
    print_ok "Sistema: $DISTRO"
fi

# Verificar Python 3
if ! check_command python3; then
    print_error "Python3 no encontrado"
    echo -e "  Instala con: ${CYAN}sudo apt install python3${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
print_ok "Python $PYTHON_VERSION encontrado"

# Verificar versión mínima de Python (3.7+)
PYTHON_MAJOR=$(python3 -c "import sys; print(sys.version_info.major)")
PYTHON_MINOR=$(python3 -c "import sys; print(sys.version_info.minor)")
if [ "$PYTHON_MAJOR" -lt 3 ] || [ "$PYTHON_MINOR" -lt 7 ]; then
    print_error "Se requiere Python 3.7 o superior"
    exit 1
fi

# Verificar pip3
if ! check_command pip3; then
    print_warn "pip3 no encontrado, intentando instalar..."
    sudo apt-get install -y python3-pip >> "$LOG_FILE" 2>&1
fi
print_ok "pip3 disponible"

# Verificar sudo
if ! check_command sudo; then
    print_error "sudo no disponible"
    exit 1
fi
print_ok "sudo disponible"

# ─────────────────────────────────────────
#   PASO 2: INSTALAR DEPENDENCIAS DEL SISTEMA
# ─────────────────────────────────────────
print_step "Instalando dependencias del sistema..."
echo -e "  ${YELLOW}Esto puede tomar unos minutos...${NC}"

# Actualizar lista de paquetes
print_ok "Actualizando lista de paquetes..."
sudo apt-get update -qq >> "$LOG_FILE" 2>&1

# Lista de paquetes necesarios
PACKAGES=(
    "python3-tk"
    "python3-pip"
    "python3-pil"
    "python3-pil.imagetk"
    "python3-numpy"
    "ffmpeg"
    "libavcodec-extra"
)

FAILED_PACKAGES=()

for pkg in "${PACKAGES[@]}"; do
    if dpkg -l "$pkg" &>/dev/null; then
        print_ok "$pkg (ya instalado)"
    else
        echo -ne "  ${YELLOW}→${NC} Instalando $pkg..."
        if sudo apt-get install -y "$pkg" >> "$LOG_FILE" 2>&1; then
            echo -e " ${GREEN}✓${NC}"
        else
            echo -e " ${RED}✗${NC}"
            FAILED_PACKAGES+=("$pkg")
        fi
    fi
done

if [ ${#FAILED_PACKAGES[@]} -gt 0 ]; then
    print_warn "Algunos paquetes fallaron: ${FAILED_PACKAGES[*]}"
    print_warn "La app puede funcionar de todas formas"
fi

# Verificar FFmpeg específicamente (crítico)
if ! check_command ffmpeg; then
    print_error "FFmpeg no se instaló correctamente"
    print_error "Sin FFmpeg ClipForge no puede funcionar"
    echo ""
    echo -e "  Intenta manualmente: ${CYAN}sudo apt install ffmpeg${NC}"
    exit 1
fi
FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -1 | cut -d' ' -f3)
print_ok "FFmpeg $FFMPEG_VERSION listo"

# ─────────────────────────────────────────
#   PASO 3: INSTALAR PAQUETES PYTHON
# ─────────────────────────────────────────
print_step "Instalando paquetes Python..."

# Pillow (crítico)
echo -ne "  ${YELLOW}→${NC} Instalando Pillow..."
if python3 -c "from PIL import Image" &>/dev/null; then
    echo -e " ${GREEN}✓ (ya disponible)${NC}"
else
    if pip3 install --user --quiet Pillow >> "$LOG_FILE" 2>&1; then
        echo -e " ${GREEN}✓${NC}"
    else
        echo -e " ${RED}✗ (continuando...)${NC}"
    fi
fi

# ttkthemes (opcional)
echo -ne "  ${YELLOW}→${NC} Instalando ttkthemes..."
if pip3 install --user --quiet ttkthemes >> "$LOG_FILE" 2>&1; then
    echo -e " ${GREEN}✓${NC}"
else
    echo -e " ${YELLOW}(opcional, omitido)${NC}"
fi

# Verificar tkinter (muy importante)
if ! python3 -c "import tkinter" &>/dev/null; then
    print_error "tkinter no está disponible"
    echo -e "  Instala con: ${CYAN}sudo apt install python3-tk${NC}"
    exit 1
fi
print_ok "tkinter disponible"

# ─────────────────────────────────────────
#   PASO 4: COPIAR ARCHIVOS
# ─────────────────────────────────────────
print_step "Copiando archivos de la aplicación..."

# Crear directorios
mkdir -p "$INSTALL_DIR"
mkdir -p "$INSTALL_DIR/assets"
mkdir -p "$INSTALL_DIR/core"
mkdir -p "$INSTALL_DIR/ui"
mkdir -p "$INSTALL_DIR/utils"
mkdir -p "$HOME/.local/bin"
mkdir -p "$DESKTOP_DIR"
mkdir -p "$HOME/.clipforge/cache"
mkdir -p "$HOME/.clipforge/temp"
mkdir -p "$HOME/.clipforge/processed"
mkdir -p "$HOME/Videos/ClipForge"

# Copiar archivos fuente
echo -ne "  ${YELLOW}→${NC} Copiando archivos..."
cp -r "$SOURCE_DIR/"*.py "$INSTALL_DIR/" 2>/dev/null || true
cp -r "$SOURCE_DIR/core/"* "$INSTALL_DIR/core/" 2>/dev/null || true
cp -r "$SOURCE_DIR/ui/"* "$INSTALL_DIR/ui/" 2>/dev/null || true
cp -r "$SOURCE_DIR/utils/"* "$INSTALL_DIR/utils/" 2>/dev/null || true
cp -r "$SOURCE_DIR/assets/"* "$INSTALL_DIR/assets/" 2>/dev/null || true
echo -e " ${GREEN}✓${NC}"

# Dar permisos de ejecución
chmod +x "$INSTALL_DIR/main.py"
print_ok "Permisos configurados"

# ─────────────────────────────────────────
#   PASO 5: GENERAR LOGO
# ─────────────────────────────────────────
print_step "Generando logo..."

cd "$INSTALL_DIR"
if python3 generate_logo.py >> "$LOG_FILE" 2>&1; then
    print_ok "Logo generado"
else
    print_warn "No se pudo generar el logo (opcional)"
fi

# ─────────────────────────────────────────
#   PASO 6: CREAR EJECUTABLE
# ─────────────────────────────────────────
print_step "Creando comando 'clipforge'..."

cat > "$BIN_LINK" << EOF
#!/bin/bash
# ClipForge Launcher
export PYTHONPATH="$INSTALL_DIR:\$PYTHONPATH"
cd "$INSTALL_DIR"
exec python3 "$INSTALL_DIR/main.py" "\$@"
EOF

chmod +x "$BIN_LINK"
print_ok "Comando creado en $BIN_LINK"

# Verificar que ~/.local/bin está en PATH
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    print_warn "~/.local/bin no está en tu PATH"
    
    # Detectar shell y agregar al perfil
    SHELL_NAME=$(basename "$SHELL")
    case "$SHELL_NAME" in
        bash)
            PROFILE="$HOME/.bashrc"
            ;;
        zsh)
            PROFILE="$HOME/.zshrc"
            ;;
        fish)
            PROFILE="$HOME/.config/fish/config.fish"
            ;;
        *)
            PROFILE="$HOME/.profile"
            ;;
    esac
    
    # Agregar al perfil si no existe
    if ! grep -q 'local/bin' "$PROFILE" 2>/dev/null; then
        echo '' >> "$PROFILE"
        echo '# ClipForge - Agregado por instalador' >> "$PROFILE"
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$PROFILE"
        print_ok "PATH actualizado en $PROFILE"
        print_warn "Reinicia la terminal o ejecuta: source $PROFILE"
    fi
fi

# ─────────────────────────────────────────
#   PASO 7: CREAR ACCESO DIRECTO .desktop
# ─────────────────────────────────────────
print_step "Creando acceso directo en menú..."

# Buscar logo
LOGO_PATH="$INSTALL_DIR/assets/logo.png"
if [ ! -f "$LOGO_PATH" ]; then
    LOGO_PATH="application-x-executable"
fi

cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=ClipForge
Name[es]=ClipForge Editor de Video
GenericName=Video Editor
GenericName[es]=Editor de Video
Comment=Editor de Video optimizado para Linux Mint
Comment[es]=Editor de Video ligero para Pentium y 6GB RAM
Exec=$BIN_LINK %F
Icon=$LOGO_PATH
Terminal=false
Categories=AudioVideo;Video;AudioVideoEditing;
Keywords=video;editor;cortar;recortar;timeline;audio;imagen;
MimeType=video/mp4;video/x-msvideo;video/quicktime;video/x-matroska;audio/mpeg;audio/wav;image/jpeg;image/png;
StartupNotify=true
StartupWMClass=clipforge
EOF

chmod 644 "$DESKTOP_FILE"

# Actualizar base de datos de menú
if check_command update-desktop-database; then
    update-desktop-database "$DESKTOP_DIR" >> "$LOG_FILE" 2>&1
    print_ok "Menú actualizado"
fi

# Actualizar caché de iconos
if check_command gtk-update-icon-cache; then
    gtk-update-icon-cache -f "$HOME/.local/share/icons" >> "$LOG_FILE" 2>&1 || true
fi

print_ok "Acceso directo creado"

# ─────────────────────────────────────────
#   PASO 8: VERIFICACIÓN FINAL
# ─────────────────────────────────────────
print_step "Verificando instalación..."

ERRORS=0

# Verificar archivos críticos
CRITICAL_FILES=(
    "$INSTALL_DIR/main.py"
    "$INSTALL_DIR/core/video_engine.py"
    "$INSTALL_DIR/ui/main_window.py"
    "$INSTALL_DIR/ui/timeline.py"
    "$BIN_LINK"
)

for f in "${CRITICAL_FILES[@]}"; do
    if [ -f "$f" ]; then
        print_ok "$(basename $f)"
    else
        print_error "Falta: $f"
        ((ERRORS++))
    fi
done

# Probar importaciones Python
echo -ne "  ${YELLOW}→${NC} Probando Python..."
if python3 -c "import tkinter; from PIL import Image; print('OK')" >> "$LOG_FILE" 2>&1; then
    echo -e " ${GREEN}✓${NC}"
else
    echo -e " ${RED}✗${NC}"
    ((ERRORS++))
fi

# ─────────────────────────────────────────
#   RESULTADO FINAL
# ─────────────────────────────────────────
echo ""
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}${BOLD}"
    echo "  ╔═══════════════════════════════════════╗"
    echo "  ║      ✓ Instalación exitosa!           ║"
    echo "  ╚═══════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "  ${BOLD}Cómo iniciar ClipForge:${NC}"
    echo ""
    echo -e "  ${CYAN}Opción 1 - Terminal:${NC}"
    echo -e "    clipforge"
    echo -e "    (o: $BIN_LINK)"
    echo ""
    echo -e "  ${CYAN}Opción 2 - Menú de aplicaciones:${NC}"
    echo -e "    Buscar 'ClipForge' en el menú"
    echo ""
    echo -e "  ${CYAN}Opción 3 - Doble clic:${NC}"
    echo -e "    $DESKTOP_FILE"
    echo ""
    echo -e "  ${YELLOW}Log de instalación: $LOG_FILE${NC}"
else
    echo -e "${RED}${BOLD}"
    echo "  ╔═══════════════════════════════════════╗"
    echo "  ║   ⚠ Instalación con $ERRORS error(es) ║"
    echo "  ╚═══════════════════════════════════════╝"
    echo -e "${NC}"
    echo -e "  Revisa el log: ${CYAN}cat $LOG_FILE${NC}"
fi

echo ""