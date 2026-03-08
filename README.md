# 📷 Arducam Multi-Camera Viewer

A real-time **3-camera simultaneous viewer** built with Python and OpenCV for Arducam USB cameras connected via a powered USB hub.

## ✨ Features
- 📺 View all **3 Arducam cameras simultaneously** in fullscreen
- 🔀 **Switch** between cameras with a single keypress
- ⚡ **300+ FPS** using multi-threaded camera reading
- 📸 Save **screenshots** instantly
- 🖥️ Auto-detects **screen resolution** and fits perfectly

## 🎮 Controls
| Key | Action |
|-----|--------|
| `0` | Show all 3 cameras |
| `1` | Fullscreen — Arducam 1 |
| `2` | Fullscreen — Arducam 2 |
| `3` | Fullscreen — Arducam 3 |
| `S` | Save screenshot |
| `Q` | Quit |

## 🛠️ Requirements
- Python 3.x
- Powered USB Hub
- 3x Arducam USB Cameras

## ⚙️ Installation
```bash
pip install opencv-python numpy
```

## ▶️ How to Run
```bash
cd 3_Arducam_Cameras
python view_3_cameras.py
```
Or simply double-click **`run.bat`**

## 📁 Project Structure
```
Arducam/
├── 3_Arducam_Cameras/
│   ├── view_3_cameras.py   ← Main viewer script
│   ├── run.bat             ← Double-click to launch
│   └── Screenshots/        ← Auto-saved screenshots
└── STEP1_find_cameras.py   ← Camera index finder tool
```

## 💡 Tips
- Always use a **powered USB hub** for stable camera feeds
- Run `STEP1_find_cameras.py` first to identify your camera indices
- Press `S` anytime to capture a screenshot (saved in Screenshots folder)

## 🔧 Tech Stack
- **Python** — Core language
- **OpenCV** — Camera capture & display
- **NumPy** — Frame processing
- **Threading** — Parallel camera reading for high FPS
