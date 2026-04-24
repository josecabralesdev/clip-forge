#!/bin/bash
# GUIA_INSTALACION.sh
# Este archivo es SOLO informativo, muestra todos los pasos

cat << 'GUIA'

╔════════════════════════════════════════════════════╗
║     GUÍA DE INSTALACIÓN - ClipForge v1.0.0        ║
╚════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  OPCIÓN A: DESDE EL ARCHIVO .tar.gz (RECOMENDADO)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  PASO 1: Abrir terminal
  ┌─────────────────────────────────────────────┐
  │  Clic derecho en el escritorio              │
  │  → "Abrir terminal aquí"                   │
  │  O busca "Terminal" en el menú              │
  └─────────────────────────────────────────────┘

  PASO 2: Ir a la carpeta de Descargas
  ┌─────────────────────────────────────────────┐
  │  cd ~/Descargas                             │
  └─────────────────────────────────────────────┘

  PASO 3: Descomprimir el archivo
  ┌─────────────────────────────────────────────┐
  │  tar -xzf clipforge-1.0.0.tar.gz           │
  └─────────────────────────────────────────────┘

  PASO 4: Entrar a la carpeta
  ┌─────────────────────────────────────────────┐
  │  cd clipforge-1.0.0                         │
  └─────────────────────────────────────────────┘

  PASO 5: Dar permisos al instalador
  ┌─────────────────────────────────────────────┐
  │  chmod +x install.sh                        │
  └─────────────────────────────────────────────┘

  PASO 6: Ejecutar el instalador
  ┌─────────────────────────────────────────────┐
  │  bash install.sh                            │
  └─────────────────────────────────────────────┘

  PASO 7: Esperar (2-5 minutos según conexión)
  ┌─────────────────────────────────────────────┐
  │  El instalador descarga dependencias        │
  │  automáticamente. Necesitas internet.       │
  └─────────────────────────────────────────────┘

  PASO 8: Iniciar ClipForge
  ┌─────────────────────────────────────────────┐
  │  clipforge                                  │
  │                                             │
  │  (Si no funciona aún, cierra y abre nueva   │
  │   terminal, o ejecuta: source ~/.bashrc)    │
  └─────────────────────────────────────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  OPCIÓN B: TODOS LOS PASOS EN UNA LÍNEA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Copia y pega esto en la terminal:

  cd ~/Descargas && tar -xzf clipforge-1.0.0.tar.gz && cd clipforge-1.0.0 && chmod +x install.sh && bash install.sh

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  SOLUCIÓN DE PROBLEMAS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Error: "Permission denied"
  → Solución: chmod +x install.sh

  Error: "python3: command not found"
  → Solución: sudo apt install python3

  Error: "No se puede encontrar el paquete ffmpeg"
  → Solución: sudo apt update && sudo apt install ffmpeg

  Error: "clipforge: command not found" después de instalar
  → Solución: source ~/.bashrc
  → O ejecuta: ~/.local/bin/clipforge

  Ver errores detallados:
  → cat /tmp/clipforge_install.log

GUIA