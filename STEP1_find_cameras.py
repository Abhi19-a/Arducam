"""
====================================================
  STEP 1: CAMERA FINDER
  Run this FIRST to find all camera index numbers.
====================================================
  This will show each camera ONE BY ONE with its
  index number so you can identify which is which.

  Press SPACE to go to next camera.
  Press Q to quit.
====================================================
"""

import cv2
import numpy as np

print("=" * 50)
print("  CAMERA FINDER — Finding all cameras...")
print("=" * 50)

# Scan all possible camera indices
found_cameras = []
print("\nScanning camera indices 0 to 9...")
for i in range(10):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            found_cameras.append(i)
            print(f"  ✅ Camera FOUND at index {i}")
        else:
            print(f"  ⚪ Index {i} — opened but no frame")
    cap.release()

if not found_cameras:
    print("\n❌ NO cameras found! Check USB connections.")
    input("Press Enter to exit.")
    exit()

print(f"\n✅ Total cameras found: {len(found_cameras)}")
print(f"   Indices: {found_cameras}")
print("\n📋 Now showing each camera one by one.")
print("   Press SPACE = next camera | Q = quit\n")

# Show each camera one by one
for idx in found_cameras:
    cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print(f"👁  Showing Camera Index {idx} — Press SPACE for next, Q to quit")

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "NO FRAME", (220, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (100, 100, 120), 2)

        frame = cv2.resize(frame, (640, 480))

        # Draw big label
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (640, 80), (20, 20, 30), -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)

        cv2.putText(frame, f"Camera Index: {idx}", (20, 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 220, 255), 2, cv2.LINE_AA)

        cv2.putText(frame, f"  {found_cameras.index(idx)+1} of {len(found_cameras)} cameras",
                    (20, 72), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 1, cv2.LINE_AA)

        # Bottom bar
        cv2.rectangle(frame, (0, 450), (640, 480), (30, 30, 45), -1)
        cv2.putText(frame, "SPACE = Next Camera   |   Q = Quit", (100, 470),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (160, 160, 180), 1, cv2.LINE_AA)

        cv2.imshow("Camera Finder — Identify Your Cameras", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            cap.release()
            cv2.destroyAllWindows()
            print("\n✅ Camera Finder done.")
            print(f"   All camera indices found: {found_cameras}")
            print("\n   Tell the assistant:")
            print("   'Index X is Arducam, Index Y is laptop camera' etc.")
            input("\n   Press Enter to exit.")
            exit()
        elif key == ord(' '):
            break

    cap.release()

cv2.destroyAllWindows()

print("\n" + "=" * 50)
print("  ALL CAMERAS SCANNED!")
print(f"  Camera indices found: {found_cameras}")
print("=" * 50)
print("\n  Now tell the assistant which index belongs")
print("  to which camera, and we'll build the viewer!\n")
input("Press Enter to exit.")
