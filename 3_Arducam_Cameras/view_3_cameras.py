"""
================================================
  3 ARDUCAM CAMERAS - Simultaneous Viewer
  WITH CAMERA SWITCH FEATURE
================================================
  Camera indices (confirmed by scan):
    index 0 = Arducam 1
    index 2 = Arducam 2
    index 3 = Arducam 3

  CONTROLS:
    0        - Show ALL 3 cameras (side by side)
    1        - Switch to Arducam 1 (full view)
    2        - Switch to Arducam 2 (full view)
    3        - Switch to Arducam 3 (full view)
    S        - Save screenshot
    Q / ESC  - Quit
================================================
"""

import cv2
import numpy as np
import time
import os
import threading
import tkinter as tk
from datetime import datetime

# ──────────────────────────────────────────────
#  Detect screen size
# ──────────────────────────────────────────────
_root = tk.Tk()
_root.withdraw()
SCREEN_W = _root.winfo_screenwidth()
SCREEN_H = _root.winfo_screenheight()
_root.destroy()
print(f"  🖥  Screen size detected: {SCREEN_W} x {SCREEN_H}")

# ──────────────────────────────────────────────
#  Camera config
# ──────────────────────────────────────────────
CAMERAS = [
    {"index": 0, "label": "Arducam 1"},
    {"index": 2, "label": "Arducam 2"},
    {"index": 3, "label": "Arducam 3"},
]

# Size for each cell in 3-camera view (fills full screen width)
SMALL_W = SCREEN_W  // 3
SMALL_H = SCREEN_H  - 34   # minus bottom bar

# Size for single camera full view
BIG_W   = SCREEN_W
BIG_H   = SCREEN_H  - 34

TITLE   = "3 Arducam Cameras — Live View"

COLORS = [
    (0,  210, 255),   # Orange — Arducam 1
    (0,  255, 120),   # Green  — Arducam 2
    (255, 80,  60),   # Blue   — Arducam 3
]
DARK   = (18, 18, 28)
BAR_BG = (35, 35, 50)


# ──────────────────────────────────────────────
#  Threaded Camera Reader
# ──────────────────────────────────────────────
class CameraThread:
    def __init__(self, cam_info):
        self.index  = cam_info["index"]
        self.label  = cam_info["label"]
        self.frame  = None
        self.active = False
        self.lock   = threading.Lock()
        self.cap    = None

    def open(self):
        backends = [
            (cv2.CAP_DSHOW, "DSHOW"),
            (cv2.CAP_MSMF,  "MSMF"),
            (cv2.CAP_ANY,   "ANY"),
        ]
        for backend, name in backends:
            cap = cv2.VideoCapture(self.index, backend)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    # Always capture at standard resolution — resize in software
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    cap.set(cv2.CAP_PROP_FPS, 30)
                    print(f"  ⏳ Warming up {self.label}...")
                    for _ in range(15):
                        cap.read()
                    self.cap    = cap
                    self.active = True
                    print(f"  ✅ {self.label} ready (index={self.index}, {name})")
                    return True
                cap.release()
            else:
                cap.release()
        print(f"  ❌ {self.label} failed (index={self.index})")
        return False

    def start(self):
        t = threading.Thread(target=self._read_loop, daemon=True)
        t.start()

    def _read_loop(self):
        while self.active:
            if self.cap:
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    with self.lock:
                        self.frame = frame

    def get_frame(self, w, h):
        with self.lock:
            if self.frame is not None:
                return cv2.resize(self.frame.copy(), (w, h))
        return None

    def stop(self):
        self.active = False
        if self.cap:
            self.cap.release()


# ──────────────────────────────────────────────
#  Drawing helpers
# ──────────────────────────────────────────────
def draw_label(frame, text, color, big=False):
    w     = frame.shape[1]
    bar_h = 50 if big else 32
    fs    = 1.0 if big else 0.6
    thick = 2
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, bar_h), BAR_BG, -1)
    cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
    cv2.rectangle(frame, (0, 0), (w, 4), color, -1)
    cv2.putText(frame, text, (12, bar_h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, fs, color, thick, cv2.LINE_AA)
    return frame


def draw_fps(frame, fps, big=False):
    h, w = frame.shape[:2]
    fs   = 0.7 if big else 0.45
    cv2.putText(frame, f"{fps:.0f}fps",
                (w - (90 if big else 60), h - 10),
                cv2.FONT_HERSHEY_SIMPLEX, fs,
                (140, 140, 160), 1, cv2.LINE_AA)
    return frame


def no_signal(w, h, label, color):
    f  = np.full((h, w, 3), DARK, dtype=np.uint8)
    cx, cy = w // 2, h // 2
    cv2.putText(f, "NO SIGNAL", (cx - 80, cy),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (70, 70, 90), 1, cv2.LINE_AA)
    cv2.putText(f, label, (cx - 55, cy + 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 1, cv2.LINE_AA)
    return f


def draw_bottom_bar(canvas, mode):
    h, w = canvas.shape[:2]
    bar  = np.full((34, w, 3), BAR_BG, dtype=np.uint8)
    canvas = np.vstack([canvas, bar])

    if mode == 0:
        msg = "0: All Cameras   1: Arducam 1   2: Arducam 2   3: Arducam 3   S: Screenshot   Q: Quit"
    else:
        msg = f"Viewing Arducam {mode}  |  Press 0 to go back to all 3   |   S: Screenshot   Q: Quit"

    cv2.putText(canvas, msg, (10, h + 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                (150, 150, 170), 1, cv2.LINE_AA)
    return canvas


def draw_switch_hint(canvas, mode):
    """Draw small numbered buttons on the 3-camera view."""
    if mode != 0:
        return canvas
    h, w = canvas.shape[:2]
    for i in range(3):
        color  = COLORS[i]
        btn_x  = 10 + i * (SMALL_W)
        btn_y  = h - 35
        cv2.rectangle(canvas, (btn_x, btn_y - 18), (btn_x + 90, btn_y + 4),
                      BAR_BG, -1)
        cv2.rectangle(canvas, (btn_x, btn_y - 18), (btn_x + 90, btn_y + 4),
                      color, 1)
        cv2.putText(canvas, f"[{i+1}] Cam {i+1}",
                    (btn_x + 5, btn_y - 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, color, 1, cv2.LINE_AA)
    return canvas


def save_screenshot(canvas):
    folder = os.path.join(os.path.dirname(__file__), "Screenshots")
    os.makedirs(folder, exist_ok=True)
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(folder, f"arducam_{ts}.png")
    cv2.imwrite(path, canvas)
    print(f"  📸 Saved: {path}")


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────
def main():
    print("=" * 50)
    print("  3 ARDUCAM CAMERAS — With Camera Switch")
    print("=" * 50)
    print("\n  Keys: 0=All  1=Cam1  2=Cam2  3=Cam3  S=Save  Q=Quit\n")

    # Start all camera threads
    cam_threads = []
    for cam in CAMERAS:
        ct = CameraThread(cam)
        if ct.open():
            ct.start()
        cam_threads.append(ct)

    opened = sum(1 for ct in cam_threads if ct.active)
    if opened == 0:
        print("❌ No cameras opened!")
        input("Press Enter to exit.")
        return

    print(f"\n✅ {opened}/3 cameras ready. Starting viewer...\n")

    cv2.namedWindow(TITLE, cv2.WINDOW_NORMAL)
    # Start in fullscreen immediately
    cv2.setWindowProperty(TITLE, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    mode        = 0   # 0 = all 3, 1/2/3 = single camera
    t0          = time.time()
    frame_count = 0
    fps         = 0.0
    flash       = 0

    while True:

        # ── MODE 0: Show all 3 side by side ──────────────
        if mode == 0:
            row = []
            for i, ct in enumerate(cam_threads):
                color = COLORS[i]
                frame = ct.get_frame(SMALL_W, SMALL_H)
                if frame is not None:
                    frame = draw_label(frame, ct.label, color)
                    frame = draw_fps(frame, fps)
                else:
                    frame = no_signal(SMALL_W, SMALL_H, ct.label, color)
                row.append(frame)

            canvas = np.hstack(row)
            canvas = draw_switch_hint(canvas, mode)
            canvas = draw_bottom_bar(canvas, mode)
            # Always fullscreen — no resize needed

        # ── MODE 1/2/3: Show single camera fullscreen ────
        else:
            i      = mode - 1
            ct     = cam_threads[i]
            color  = COLORS[i]
            frame  = ct.get_frame(BIG_W, BIG_H)

            if frame is not None:
                frame = draw_label(frame, ct.label + "  —  Full View", color, big=True)
                frame = draw_fps(frame, fps, big=True)
                canvas = frame
            else:
                canvas = no_signal(BIG_W, BIG_H, ct.label, color)

            canvas = draw_bottom_bar(canvas, mode)
            # Always fullscreen — no resize needed

        # Flash effect on screenshot
        if flash > 0:
            wh = np.full_like(canvas, 255)
            cv2.addWeighted(wh, flash / 5.0, canvas, 1 - flash / 5.0, 0, canvas)
            flash -= 1

        cv2.imshow(TITLE, canvas)

        # FPS
        frame_count += 1
        elapsed = time.time() - t0
        if elapsed >= 1.0:
            fps         = frame_count / elapsed
            frame_count = 0
            t0          = time.time()

        key = cv2.waitKey(1) & 0xFF

        if key in (ord('q'), 27):
            break
        elif key == ord('0'):
            mode = 0
            # Stay fullscreen — just switch back to 3-camera layout
            print("  📷📷📷 Showing all 3 cameras")
        elif key == ord('1'):
            mode = 1
            cv2.setWindowProperty(TITLE, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            print("  📷 Switched to Arducam 1 — FULLSCREEN")
        elif key == ord('2'):
            mode = 2
            cv2.setWindowProperty(TITLE, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            print("  📷 Switched to Arducam 2 — FULLSCREEN")
        elif key == ord('3'):
            mode = 3
            cv2.setWindowProperty(TITLE, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            print("  📷 Switched to Arducam 3 — FULLSCREEN")
        elif key == ord('s'):
            save_screenshot(canvas)
            flash = 5

    for ct in cam_threads:
        ct.stop()
    cv2.destroyAllWindows()
    print("\n✅ Closed. Bye!")


if __name__ == "__main__":
    main()
