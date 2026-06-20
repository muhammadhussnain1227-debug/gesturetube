# 🎬 Real-Time YouTube Gesture Controller

**Control YouTube playback using natural hand gestures detected by your webcam in real-time!** 🖐️

No mouse clicks, no keyboard — just use intuitive hand movements to play, pause, adjust volume, and navigate videos. Perfect for hands-free browsing, presentations, or accessibility needs.

---

## ✨ Features

- ✅ **Real-time hand gesture recognition** — 30+ FPS processing using MediaPipe
- ✅ **6 unique gestures** — Play, pause, volume up/down, next/previous video
- ✅ **Smart cooldown system** — Prevents accidental double-triggers
- ✅ **Live visual feedback** — On-screen gesture detection & finger status display
- ✅ **Zero external dependencies** — All-in-one Python file (no complex setup)
- ✅ **Cross-platform** — Works on Windows, macOS, and Linux
- ✅ **Highly customizable** — Adjust detection confidence, gesture mapping, and UI

---

## 📋 Requirements

| Requirement | Version/Details |
|---|---|
| **Python** | 3.8 – 3.11 |
| **OS** | Windows 10+, macOS 10.14+, Ubuntu 18.04+ |
| **Webcam** | Any USB or built-in camera (720p+ recommended) |
| **Browser** | Chrome, Firefox, Edge, Safari with YouTube open |
| **Internet** | Required for YouTube access only |

---

## 🚀 Quick Start

### Windows (Easiest)
1. **Download** the project folder
2. **Double-click** `setup_and_run.bat`
3. A command window will install dependencies and start the app
4. **Sit back** — your webcam will open and start detecting gestures!

### macOS / Linux
```bash
chmod +x setup_and_run.sh
./setup_and_run.sh
```

### Manual Install (Any OS)
```bash
# 1. Create & activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the app
python gesture_controller.py
```

### ℹ️ First Time?
- **Point your face toward the webcam**
- **Make sure your hands are clearly visible**
- **YouTube tab should be active** in your browser (for keyboard input to work)
- **2-3 feet away from camera** is ideal for best detection

---

## 🖐️ Gesture Reference

| Gesture | How to Make | Action | Tips |
|---|---|---|---|
| **Open Palm** ✋ | All 5 fingers extended, hand facing camera | ▶️ Play / Pause toggle | Keep hand steady for 0.5s |
| **Closed Fist** ✊ | All fingers curled inward | ⏸️ Pause (alternative to palm) | Make a tight fist |
| **✌️ Peace Sign** | Index + middle up, other fingers down | 🔊 Volume Up | Keep other fingers pressed |
| **Ring + Pinky Up** | Only ring & pinky extended | 🔉 Volume Down | Pinky must be visible |
| **🤙 Pinky Only** | Only pinky extended | ⏭️ Next Video | Other fingers must be curled |
| **4-Finger Up** | Index, middle, ring up (no pinky) | ⏮️ Previous Video | Pinky must be clearly down |

**💡 Pro Tips:**
- Hold each gesture **steady for 0.5 seconds** for reliable detection
- **2-second cooldown** between actions (prevents accidental triggers)
- Keep your **hand within the webcam frame**
- **Good lighting** dramatically improves accuracy
- The app will **ignore failed detections** and wait for the next gesture
- Use **contrasting colors** (dark sleeves vs light background helps)

---

## 🖥️ On-Screen Display

```
┌────────────────────────────────────────────────┐
│         ▶ Play Video           [FPS: 28.4]     │
│                                                │
│   [hand landmarks drawn here]     GESTURES    │
│                                  Open Palm    │
│                                  Closed Fist  │
│                                  ...          │
│  [T] [I] [M] [R] [P]                          │
│  UP  DN  DN  DN  DN                           │
└────────────────────────────────────────────────┘
```

- **Top centre** — detected gesture name
- **Top right** — FPS counter
- **Bottom left** — finger status (green = up, red = down)
- **Right panel** — gesture cheat-sheet

---

## 🏗️ Project Structure

```
youtube_gesture_controller/
├── gesture_controller.py   ← Main application (all code)
├── requirements.txt        ← Python dependencies
├── setup_and_run.bat       ← Windows one-click launcher
├── setup_and_run.sh        ← macOS/Linux one-click launcher
└── README.md               ← This file
```

### Class Architecture

```
GestureController          ← Main app / webcam loop
├── HandDetector           ← MediaPipe wrapper, landmark extraction
├── GestureRecognizer      ← Rule-based finger → gesture mapping
├── ActionController       ← PyAutoGUI key presses + cooldown
└── HUD                    ← All OpenCV drawing / overlays
```

---

## ⚙️ Configuration & Customization

### Quick Settings
Edit these constants at the top of `gesture_controller.py`:

| Constant | Default | Range | Description |
|---|---|---|---|
| `COOLDOWN_SECONDS` | `2.0` | 0.5–5.0 | Time between gesture actions (seconds) |
| `CAMERA_INDEX` | `0` | 0, 1, 2... | Webcam device index (try `1` if default fails) |
| `FRAME_WIDTH` | `1280` | 640–1920 | Capture resolution width (pixels) |
| `FRAME_HEIGHT` | `720` | 480–1080 | Capture resolution height (pixels) |
| `MAX_HANDS` | `1` | 1–2 | Number of hands to detect simultaneously |

### Advanced Tuning
```python
# MediaPipe detection confidence (0.0–1.0, default 0.75)
detection_confidence=0.75   # Higher = stricter detection

# MediaPipe tracking confidence (0.0–1.0, default 0.75)
tracking_confidence=0.75    # Higher = smoother tracking
```

**🎯 For better accuracy:**
- ↑ Increase `detection_confidence` if getting false positives
- ↓ Decrease `detection_confidence` if gestures are missed
- Increase `FRAME_WIDTH` & `FRAME_HEIGHT` for higher-res input
- Adjust `COOLDOWN_SECONDS` based on your gesture speed

---

## 🔑 How It Works

1. **OpenCV** captures webcam frames at 30 FPS.
2. **MediaPipe Hands** detects 21 3D landmarks on the hand.
3. **Finger detection** compares tip vs. PIP joint coordinates:
   - Finger is **UP** when tip y < PIP y (tip is higher on screen).
   - Thumb is **UP** when tip x < IP x (tip is further left for right hand).
4. **Rule-based recognizer** maps the 5-boolean finger array to a gesture name.
5. **ActionController** fires the correct `pyautogui` key if cooldown has elapsed and the gesture is new.
6. **HUD** draws all overlays on each frame before display.

---

## 🎮 Controls

| Key | Action |
|---|---|
| **Q** or **ESC** | Quit the app cleanly |
| **Space** | Pause/Resume gesture detection (freeze display) |
| **Click on the app window** | Auto-focuses YouTube tab (if open) |

---

## 📊 On-Screen Display Explained

```
┌────────────────────────────────────────────────┐
│         ▶ Play Video           [FPS: 28.4]     │  ← Current gesture & FPS counter
│                                                │
│   [hand landmarks drawn here]     GESTURES    │  ← Visual feedback
│                                  Open Palm    │  ← Gesture legend
│                                  Closed Fist  │
│                                  ...          │
│  [T] [I] [M] [R] [P]                          │  ← Finger status
│  UP  DN  DN  DN  DN                           │  (T=Thumb, I/M/R/P=fingers)
└────────────────────────────────────────────────┘
```

- **Top center** — Current detected gesture name
- **Top right** — FPS (frames per second) counter
- **Center** — Hand landmarks & finger connections (green dots + white lines)
- **Bottom left** — Finger status (🟢 = extended, 🔴 = curled)
- **Right panel** — Gesture reference cheat-sheet

---

## ⚡ Performance Tips

1. **Good lighting is critical** — Shadows confuse detection
2. **High contrast clothing** — Light skin on dark sleeve = better detection
3. **Stable hand positioning** — Keep hand in frame, not jerky
4. **Increase confidence thresholds** if getting false positives
5. **Lower frame resolution** if FPS drops below 15
6. **Use Python 3.10 or 3.11** for best MediaPipe performance
7. **Keep YouTube tab focused** for keyboard input to work

---

## 📦 Dependencies

What each library does:

- **OpenCV (`opencv-python`)** — Captures webcam frames, draws overlays
- **MediaPipe (`mediapipe`)** — Real-time hand detection & landmark tracking
- **PyAutoGUI (`pyautogui`)** — Simulates keyboard presses for YouTube control

See `requirements.txt` for exact versions.

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| **Webcam not opening** | 1. Try `CAMERA_INDEX = 1` in settings<br>2. Check if another app uses the camera<br>3. Restart the app |
| **`ModuleNotFoundError`** | Run `pip install -r requirements.txt` inside the activated venv |
| **Gestures not triggering in YouTube** | 1. Click the YouTube tab to give it focus<br>2. Check browser keyboard controls are enabled<br>3. Verify gesture is held for 0.5+ seconds |
| **macOS camera permission denied** | System Settings → Privacy & Security → Camera → enable your terminal/IDE |
| **Linux camera not detected** | `sudo usermod -aG video $USER` then log out and back in |
| **MediaPipe fails on Python 3.12** | Use Python 3.10 or 3.11 instead |
| **Low FPS or lag** | 1. Reduce `FRAME_WIDTH`/`FRAME_HEIGHT`<br>2. Close other apps<br>3. Increase `detection_confidence` to 0.9 |
| **Gestures detected incorrectly** | 1. Improve lighting<br>2. Wear contrasting clothing<br>3. Adjust `detection_confidence` down to 0.6 |
| **App crashes on startup** | 1. Delete `venv` folder and reinstall<br>2. Try Python 3.10<br>3. Check internet (downloads MediaPipe models) |

**💡 Debug Tips:**
- Add print statements to `gesture_controller.py` to see detected landmarks
- Check hand position is within green rectangle on display
- Ensure index and thumb are clearly visible

---

## 🔬 How It Works (Technical Details)

### Gesture Detection Pipeline

```
Video Frame (30 FPS)
    ↓
OpenCV capture from webcam
    ↓
MediaPipe Hands → detects 21 3D landmarks
    ↓
Normalize landmarks to pixel coordinates [0-1280, 0-720]
    ↓
Extract 5-finger states (UP/DOWN based on landmark comparison)
    ↓
Rule-based recognizer → match finger pattern to gesture
    ↓
Check cooldown timer
    ↓
If gesture changed & cooldown elapsed → PyAutoGUI key press
    ↓
HUD rendering + display on screen
```

### Finger Detection Logic

Each finger has 3 joints: MCP (base), PIP (middle), DIP (tip)

- **Index/Middle/Ring/Pinky** → Compare tip Y vs PIP Y
  - If `tip.y < pip.y` → finger is **UP** ✅
  - If `tip.y > pip.y` → finger is **DOWN** ❌
  
- **Thumb** → Compare tip X vs IP (interphalangeal) X
  - If `tip.x < ip.x` → thumb is **UP** ✅ (further left for right hand)
  - If `tip.x > ip.x` → thumb is **DOWN** ❌

### Gesture Recognition

Combines 5-finger boolean array `[Thumb, Index, Middle, Ring, Pinky]`:

```python
OPEN_PALM     = [1, 1, 1, 1, 1]  # All fingers up
CLOSED_FIST   = [0, 0, 0, 0, 0]  # All fingers down
INDEX_MIDDLE  = [0, 1, 1, 0, 0]  # Peace sign
RING_PINKY    = [0, 0, 0, 1, 1]  # Two fingers up
PINKY_ONLY    = [0, 0, 0, 0, 1]  # Pinky only
NO_PINKY      = [0, 1, 1, 1, 0]  # All but pinky
```

---

## ⚠️ Limitations & Known Issues

- **Single hand only** — Detects one hand at a time (multi-hand support possible with code change)
- **Requires full hand visibility** — Partial occlusion or hand outside frame fails detection
- **Poor in low light** — Shadows, backlighting, and dark rooms reduce accuracy significantly
- **No gesture customization UI** — Must edit Python code to add/change gestures
- **YouTube tab focus required** — Keyboard presses don't work if browser window isn't focused
- **Rule-based only** — No machine learning, uses hardcoded finger patterns
- **Right-hand optimized** — Left-hand detection works but coordinate logic assumes right hand

---

## 🚀 Future Enhancements

- [ ] **Custom gesture recording** — Train your own gestures via GUI
- [ ] **Multi-hand support** — Detect & use 2 hands simultaneously
- [ ] **Platform support** — Netflix, Twitch, Vimeo, local video players
- [ ] **Machine learning** — Neural network for more flexible gesture recognition
- [ ] **Gesture history** — Track usage stats & most common gestures
- [ ] **Hand pose visualizer** — 3D hand skeleton display
- [ ] **Accessibility features** — Hand fatigue warnings, adjustable sensitivity
- [ ] **Voice integration** — Combine voice + gesture control
- [ ] **Configuration GUI** — No-code settings editor
- [ ] **Performance mode** — Lower-res detection for slower hardware

---

## 📄 License

This project is open source and free to use for personal and educational purposes.

---

## 🙏 Credits & Support

- **MediaPipe** — Google's hand detection framework
- **OpenCV** — Real-time computer vision library
- **PyAutoGUI** — Python GUI automation

**Questions or issues?** Check the Troubleshooting section or open an issue on GitHub.

---

**Last Updated:** June 2026 | Made with ❤️ for gesture enthusiasts!
