╔══════════════════════════════════════════════════════╗
║              ⚒ ClipForge v1.0.0                     ║
║        Editor de Video para Linux Mint               ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║  🎨 DISEÑO                                           ║
║  • Tema oscuro moderno (#0F0F1A base)                ║
║  • Acento naranja (#FF6B35) + cyan (#00D4FF)         ║
║  • Icono: ⚒ (forja de clips)                        ║
║                                                      ║
║  ✂ CARACTERÍSTICAS                                   ║
║  • Timeline con tracks V1,V2,A1,A2,IMG               ║
║  • Recorte de Aspect Ratio (16:9,9:16,1:1,4:3...)    ║
║  • Transiciones: Fade, Dissolve, Slide, Zoom         ║
║  • Filtros: Brillo, Contraste, Sepia, B&N...         ║
║  • Preview en tiempo real                            ║
║  • Exportar: 480p,720p,1080p,Vertical,GIF            ║
║  • Guardar/abrir proyectos (.cfp)                    ║
║                                                      ║
║  ⚡ OPTIMIZACIONES (Pentium + 6GB)                   ║
║  • FFmpeg ultrafast preset                           ║
║  • Thumbnails en caché                               ║
║  • Hilos separados para procesamiento                ║
║  • Preview a 640x360 (bajo consumo)                  ║
║  • Limpieza automática de temporales                 ║
║                                                      ║
║  🛠 TECH STACK                                       ║
║  • Python 3 + Tkinter (nativo Linux)                 ║
║  • FFmpeg (motor de video)                           ║
║  • Pillow (thumbnails/imágenes)                      ║
║  • Threading (sin bloqueo de UI)                     ║
╚══════════════════════════════════════════════════════╝

# ══════════════════════════════════════════════════════
#   COMANDOS RÁPIDOS - Copia y pega en la terminal
# ══════════════════════════════════════════════════════

# ── DESCOMPRIMIR E INSTALAR ──────────────────────────
tar -xzf clipforge-1.0.0.tar.gz && cd clipforge-1.0.0 && chmod +x install.sh && bash install.sh

# ── SOLO DAR PERMISOS Y EJECUTAR ────────────────────
chmod +x install.sh && bash install.sh

# ── INICIAR LA APP ──────────────────────────────────
clipforge

# ── INICIAR SI clipforge NO ESTÁ EN PATH ────────────
~/.local/bin/clipforge

# ── INICIAR DIRECTAMENTE CON PYTHON ─────────────────
python3 ~/.local/share/clipforge/main.py

# ── VER LOG DE INSTALACIÓN ──────────────────────────
cat /tmp/clipforge_install.log

# ── DESINSTALAR ──────────────────────────────────────
bash ~/.local/share/clipforge/uninstall.sh

# ── REINSTALAR (si algo falló) ───────────────────────
bash install.sh 2>&1 | tee ~/clipforge_reinstall.log

# ── INSTALAR SOLO FFMPEG (si faltó) ─────────────────
sudo apt update && sudo apt install -y ffmpeg libavcodec-extra

# ── INSTALAR SOLO PYTHON DEPS (si faltaron) ─────────
pip3 install --user Pillow ttkthemes

# ── REFRESCAR PATH SIN REINICIAR TERMINAL ───────────
source ~/.bashrc