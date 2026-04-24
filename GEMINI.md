# ⚒ ClipForge - Senior Engineer Instructional Context

ClipForge is a lightweight, high-performance video editor specifically optimized for Linux Mint (and other Debian-based distributions) with limited hardware resources (e.g., Pentium CPUs and 6GB RAM). It leverages Python 3, Tkinter for the UI, and FFmpeg as the processing engine.

## 🏗 Project Architecture

- **Root (`/`)**: Entry points (`main.py`), logo generation, and distribution scripts.
- **`core/`**: The "engine" room.
    - `video_engine.py`: Wrapper for FFmpeg commands (probing, thumbnailing, frame extraction).
    - `effects.py`: Video filter and effect definitions.
    - `exporter.py`: Orchestrates the final rendering/encoding process.
- **`ui/`**: The interface layer using Tkinter.
    - `main_window.py`: Orchestrates the layout, menus, and high-level interaction.
    - `timeline.py`: Custom Canvas-based widget for multi-track editing.
    - `preview.py`: Frame-by-frame video preview using Pillow and Tkinter.
    - `properties_panel.py`: Controls for clip modification and effects.
    - `styles.py`: Centralized theme definition (Dark Mode).

## 🚀 Key Commands

### Development & Execution
- **Run the App**: `python3 main.py`
- **Generate Assets**: `python3 generate_logo.py` (Automatically called by `main.py` if missing).

### Packaging & Distribution
- **Build Package**: `bash build_package.sh` (Creates a tar.gz for distribution).
- **Alternative Build**: `bash make_package.sh` (Script for local construction).
- **Installer**: `bash install.sh` (Installs system dependencies, copies files to `~/.local/share/clipforge`, and creates a desktop entry).

## 🛠 Tech Stack & Dependencies

- **Primary Language**: Python 3.7+
- **UI Framework**: Tkinter (Native)
- **Image Processing**: Pillow (PIL)
- **Multimedia Engine**: FFmpeg (Crucial dependency)
- **Math/Data**: NumPy

## 📝 Development Conventions

- **Hardware Optimization**: Always prioritize performance. Use `threading` for blocking operations (I/O, FFmpeg calls) to keep the UI responsive.
- **UI Styling**: Use `COLORS` and `FONTS` from `ui/styles.py`. Tkinter does not support alpha channel in hex colors (no 8-digit hex); use solid colors from the theme for backgrounds.
- **FFmpeg Integration**: Prefer subprocess calls to FFmpeg for processing. Optimize encoding with `ultrafast` presets for low-end hardware.
- **File Paths**: Use `pathlib.Path` for cross-platform compatibility. The app stores data in `~/.clipforge`.

## 🧪 Testing & Validation
- **Verification**: Run `python3 main.py` to ensure UI stability.
- **Packaging**: Verify `build_package.sh` runs without `mv` errors and produces a valid `.tar.gz`.
