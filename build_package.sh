#!/bin/bash
# build_package.sh
# Ejecuta esto en tu máquina de desarrollo para crear el paquete

set -e

APP="clipforge"
VERSION="1.0.0"
PACKAGE_NAME="${APP}-${VERSION}"
BUILD_DIR="/tmp/${PACKAGE_NAME}"

echo "📦 Creando paquete ${PACKAGE_NAME}.tar.gz..."

# Limpiar build anterior
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

# Copiar estructura
mkdir -p "$BUILD_DIR"/{core,ui,utils,assets}

# Archivos raíz
for f in main.py generate_logo.py requirements.txt; do
    [ -f "$f" ] && cp "$f" "$BUILD_DIR/"
done

# Módulos
cp core/*.py   "$BUILD_DIR/core/"   2>/dev/null || true
cp ui/*.py     "$BUILD_DIR/ui/"     2>/dev/null || true
cp utils/*.py  "$BUILD_DIR/utils/"  2>/dev/null || true

# Assets
touch "$BUILD_DIR/assets/.gitkeep"

# Scripts
cp install.sh   "$BUILD_DIR/"
cp uninstall.sh "$BUILD_DIR/" 2>/dev/null || true
chmod +x "$BUILD_DIR/install.sh"

# Archivos de texto
cat > "$BUILD_DIR/README.txt" << 'READMEEOF'
╔══════════════════════════════════════════╗
║       ⚒ ClipForge v1.0.0               ║
║  Editor de Video para Linux Mint        ║
╚══════════════════════════════════════════╝

REQUISITOS:
  • Linux Mint 20+ (Ubuntu 20.04+)
  • Python 3.7+
  • FFmpeg
  • 512MB espacio en disco
  • 1GB RAM mínimo (6GB recomendado)

INSTALACIÓN:
  1. Abre una terminal
  2. Navega a esta carpeta:
       cd ~/Descargas/clipforge-1.0.0
  3. Da permisos al instalador:
       chmod +x install.sh
  4. Ejecuta el instalador:
       bash install.sh
  5. Sigue las instrucciones en pantalla

INICIAR LA APP:
  • Terminal:  clipforge
  • Menú:      Buscar "ClipForge"

DESINSTALAR:
  bash uninstall.sh

PROBLEMAS:
  Ver log: cat /tmp/clipforge_install.log
READMEEOF

cat > "$BUILD_DIR/uninstall.sh" << 'UNEOF'
#!/bin/bash
echo "Desinstalando ClipForge..."
rm -rf "$HOME/.local/share/clipforge"
rm -f  "$HOME/.local/bin/clipforge"
rm -f  "$HOME/.local/share/applications/clipforge.desktop"
rm -rf "$HOME/.clipforge"
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "✓ ClipForge desinstalado"
UNEOF
chmod +x "$BUILD_DIR/uninstall.sh"

# Crear el .tar.gz
ORIGIN_DIR=$(pwd)
cd /tmp
tar -czf "${PACKAGE_NAME}.tar.gz" "${PACKAGE_NAME}/"

# Mover al directorio original
mv "/tmp/${PACKAGE_NAME}.tar.gz" "$ORIGIN_DIR/"
cd "$ORIGIN_DIR"

echo ""
echo "✓ Paquete creado: ${PACKAGE_NAME}.tar.gz"
echo "  Tamaño: $(du -sh ${PACKAGE_NAME}.tar.gz | cut -f1)"
echo ""
echo "Para instalar:"
echo "  tar -xzf ${PACKAGE_NAME}.tar.gz"
echo "  cd ${PACKAGE_NAME}"
echo "  bash install.sh"