"""
Real-Time YouTube Gesture Controller
=====================================
Controls YouTube playback using hand gestures detected via webcam.

Libraries: OpenCV, MediaPipe, PyAutoGUI
Author: Gesture Controller Project
"""

import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import time


# ─────────────────────────────────────────────
#  CONFIGURATION CONSTANTS
# ─────────────────────────────────────────────
COOLDOWN_SECONDS = 2.0       # Minimum seconds between gesture actions
CAMERA_INDEX     = 0         # Default webcam index (change if needed)
FRAME_WIDTH      = 800
FRAME_HEIGHT     = 500
MAX_HANDS        = 1         # Only track one hand at a time

# MediaPipe landmark indices for finger tips and PIP joints
FINGER_TIPS = [8, 12, 16, 20]   # Index, Middle, Ring, Pinky tips
FINGER_PIPS = [6, 10, 14, 18]   # Index, Middle, Ring, Pinky middle joints
THUMB_TIP   = 4
THUMB_IP    = 3


# ─────────────────────────────────────────────
#  COLOUR PALETTE  (BGR)
# ─────────────────────────────────────────────
COLOR_GREEN  = (0, 255, 100)
COLOR_RED    = (0, 60, 255)
COLOR_BLUE   = (255, 140, 0)
COLOR_YELLOW = (0, 230, 255)
COLOR_WHITE  = (255, 255, 255)
COLOR_BLACK  = (0, 0, 0)
COLOR_CYAN   = (255, 220, 0)
COLOR_PURPLE = (220, 0, 200)
COLOR_ORANGE = (0, 165, 255)


# ─────────────────────────────────────────────
#  GESTURE DEFINITIONS
# ─────────────────────────────────────────────
GESTURES = {
    "OPEN_PALM":      {"label": "▶  Play Video",        "color": COLOR_GREEN,  "key": "k"},
    "CLOSED_FIST":    {"label": "⏸  Pause Video",       "color": COLOR_RED,    "key": "k"},
    "INDEX_MIDDLE":   {"label": "🔊  Volume Up",         "color": COLOR_YELLOW, "key": "up"},
    "RING_PINKY":     {"label": "🔉  Volume Down",       "color": COLOR_BLUE,   "key": "down"},
    "PINKY_ONLY":     {"label": "⏭  Next Video",        "color": COLOR_CYAN,   "key": "shift+n"},
    "NO_PINKY":       {"label": "⏮  Previous Video",    "color": COLOR_PURPLE, "key": "shift+p"},
    "NONE":           {"label": "No Gesture",            "color": COLOR_WHITE,  "key": None},
}


# ─────────────────────────────────────────────
#  CLASS: HandDetector
# ─────────────────────────────────────────────
class HandDetector:
    """
    Wraps MediaPipe Hands to detect and draw hand landmarks.
    Provides a helper to determine which fingers are extended.
    """

    def __init__(self, max_hands: int = 1, detection_confidence: float = 0.75,
                 tracking_confidence: float = 0.75):
        self.mp_hands    = mp.solutions.hands
        self.mp_draw     = mp.solutions.drawing_utils
        self.mp_styles   = mp.solutions.drawing_styles

        # Initialise MediaPipe Hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

        # Custom landmark drawing spec (bright green dots)
        self.landmark_spec = self.mp_draw.DrawingSpec(
            color=COLOR_GREEN, thickness=2, circle_radius=4
        )
        # Custom connection drawing spec (white lines)
        self.connection_spec = self.mp_draw.DrawingSpec(
            color=COLOR_WHITE, thickness=2
        )

    def find_hands(self, frame_bgr: "np.ndarray", draw: bool = True):
        """
        Process a BGR frame and optionally draw landmarks.
        Returns (annotated_frame, results).
        """
        # MediaPipe works on RGB
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        frame_rgb.flags.writeable = False
        results = self.hands.process(frame_rgb)
        frame_rgb.flags.writeable = True

        if draw and results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame_bgr,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.landmark_spec,
                    self.connection_spec,
                )

        return frame_bgr, results

    def get_landmark_list(self, results, frame_shape, hand_index: int = 0):
        """
        Convert normalized landmarks to pixel coordinates.
        Returns a list of (x, y) tuples for all 21 landmarks,
        or an empty list if no hand is detected.
        """
        if not results.multi_hand_landmarks:
            return []

        h, w, _ = frame_shape
        hand_lms = results.multi_hand_landmarks[hand_index]
        return [
            (int(lm.x * w), int(lm.y * h))
            for lm in hand_lms.landmark
        ]

    @staticmethod
    def fingers_up(landmarks: list) -> list:
        """
        Determine which fingers are extended (up).

        Logic:
          - Thumb : tip is to the LEFT of IP joint (for right hand).
                    Uses x-axis comparison.
          - Other fingers: tip y-coordinate is ABOVE (less than) PIP joint y.

        Returns a list of booleans: [thumb, index, middle, ring, pinky]
        """
        if len(landmarks) < 21:
            return [False] * 5

        up = [False] * 5

        # Thumb — horizontal check
        up[0] = landmarks[THUMB_TIP][0] < landmarks[THUMB_IP][0]

        # Four fingers — vertical check
        for i, (tip, pip) in enumerate(zip(FINGER_TIPS, FINGER_PIPS)):
            up[i + 1] = landmarks[tip][1] < landmarks[pip][1]

        return up  # [thumb, index, middle, ring, pinky]


# ─────────────────────────────────────────────
#  CLASS: GestureRecognizer
# ─────────────────────────────────────────────
class GestureRecognizer:
    """
    Maps a boolean finger-state list to a named gesture string.
    All recognition is rule-based — no ML or datasets.
    """

    @staticmethod
    def recognize(fingers: list) -> str:
        """
        fingers = [thumb, index, middle, ring, pinky]  (True = up)

        Gesture rules:
          OPEN_PALM    → all 5 fingers up
          CLOSED_FIST  → all 5 fingers down
          INDEX_MIDDLE → index & middle up, ring & pinky down
          RING_PINKY   → ring & pinky up, index & middle down
          PINKY_ONLY   → only pinky up
          NO_PINKY     → index, middle, ring up — pinky down
          NONE         → everything else
        """
        if len(fingers) < 5:
            return "NONE"

        thumb, index, middle, ring, pinky = fingers

        # ── Open Palm ── all fingers up
        if all(fingers):
            return "OPEN_PALM"

        # ── Closed Fist ── all fingers down
        if not any(fingers):
            return "CLOSED_FIST"

        # ── Pinky Only ── only pinky up
        if pinky and not index and not middle and not ring and not thumb:
            return "PINKY_ONLY"

        # ── All fingers up except pinky ──
        if index and middle and ring and not pinky:
            return "NO_PINKY"

        # ── Index + Middle up ── volume up
        if index and middle and not ring and not pinky:
            return "INDEX_MIDDLE"

        # ── Ring + Pinky up ── volume down
        if ring and pinky and not index and not middle:
            return "RING_PINKY"

        return "NONE"


# ─────────────────────────────────────────────
#  CLASS: ActionController
# ─────────────────────────────────────────────
class ActionController:
    """
    Executes keyboard actions via PyAutoGUI.
    Enforces a cooldown between successive actions and prevents
    the same gesture from firing repeatedly without a reset.
    """

    def __init__(self, cooldown: float = COOLDOWN_SECONDS):
        self.cooldown         = cooldown
        self.last_action_time = 0.0
        self.last_gesture     = "NONE"

    def trigger(self, gesture: str) -> bool:
        """
        Fire the keyboard shortcut for *gesture* if:
          1. The gesture has an assigned key.
          2. The cooldown period has elapsed.
          3. The gesture differs from the last triggered gesture.

        Returns True if an action was taken.
        """
        now = time.time()
        info = GESTURES.get(gesture)

        if info is None or info["key"] is None:
            return False

        cooldown_ok   = (now - self.last_action_time) >= self.cooldown
        gesture_changed = (gesture != self.last_gesture)

        if cooldown_ok and gesture_changed:
            key = info["key"]
            # Handle hotkeys like "shift+n"
            if "+" in key:
                parts = key.split("+")
                pyautogui.hotkey(*parts)
            else:
                pyautogui.press(key)

            self.last_action_time = now
            self.last_gesture     = gesture
            return True

        return False

    def reset_gesture(self):
        """Call when gesture returns to NONE so the same gesture can fire again."""
        self.last_gesture = "NONE"


# ─────────────────────────────────────────────
#  CLASS: HUD (Heads-Up Display)
# ─────────────────────────────────────────────
class HUD:
    """
    Draws all on-screen overlays: gesture label, FPS counter,
    finger status indicators, and instruction panel.
    """

    def __init__(self):
        self.font       = cv2.FONT_HERSHEY_DUPLEX
        self.font_sm    = cv2.FONT_HERSHEY_SIMPLEX
        self.fps_buffer = []          # Rolling window for FPS smoothing

    # ── helpers ─────────────────────────────
    @staticmethod
    def _draw_rounded_rect(frame, x1, y1, x2, y2, radius, color, alpha=0.55):
        """Draw a semi-transparent rounded rectangle."""
        overlay = frame.copy()
        cv2.rectangle(overlay, (x1 + radius, y1), (x2 - radius, y2), color, -1)
        cv2.rectangle(overlay, (x1, y1 + radius), (x2, y2 - radius), color, -1)
        for cx, cy in [(x1+radius, y1+radius), (x2-radius, y1+radius),
                       (x1+radius, y2-radius), (x2-radius, y2-radius)]:
            cv2.circle(overlay, (cx, cy), radius, color, -1)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    # ── public draw methods ──────────────────
    def draw_gesture_label(self, frame, gesture: str, action_fired: bool):
        """Large gesture label at the top-centre of the frame."""
        h, w = frame.shape[:2]
        info  = GESTURES.get(gesture, GESTURES["NONE"])
        label = info["label"]
        color = info["color"] if gesture != "NONE" else COLOR_WHITE

        # Background pill
        self._draw_rounded_rect(frame, w//2 - 180, 14, w//2 + 180, 66, 16,
                                 COLOR_BLACK, alpha=0.55)

        # Gesture text
        cv2.putText(frame, label, (w//2 - 140, 53),
                    self.font, 0.95, color, 2, cv2.LINE_AA)

        # Flash "ACTION!" when triggered
        if action_fired:
            cv2.putText(frame, "ACTION!", (w//2 + 90, 53),
                        self.font_sm, 0.75, COLOR_ORANGE, 2, cv2.LINE_AA)

    def draw_fps(self, frame, fps: float):
        """FPS counter in the top-right corner."""
        h, w = frame.shape[:2]
        text = f"FPS: {fps:.1f}"
        self._draw_rounded_rect(frame, w - 135, 10, w - 10, 50, 10, COLOR_BLACK)
        cv2.putText(frame, text, (w - 128, 38),
                    self.font_sm, 0.7, COLOR_GREEN, 2, cv2.LINE_AA)

    def draw_finger_status(self, frame, fingers: list):
        """Five coloured circles showing which fingers are up/down."""
        h, w = frame.shape[:2]
        names  = ["T", "I", "M", "R", "P"]
        ox, oy = 20, h - 80          # origin

        self._draw_rounded_rect(frame, ox - 10, oy - 35,
                                 ox + len(names) * 46, oy + 32, 10, COLOR_BLACK)

        for i, (name, up) in enumerate(zip(names, fingers)):
            cx = ox + i * 46 + 12
            col = COLOR_GREEN if up else COLOR_RED
            cv2.circle(frame, (cx, oy), 18, col, -1)
            cv2.circle(frame, (cx, oy), 18, COLOR_WHITE, 1)
            cv2.putText(frame, name, (cx - 7, oy + 6),
                        self.font_sm, 0.55, COLOR_BLACK, 2, cv2.LINE_AA)
            state = "UP" if up else "DN"
            cv2.putText(frame, state, (cx - 12, oy + 28),
                        self.font_sm, 0.38, COLOR_WHITE, 1, cv2.LINE_AA)

    def draw_legend(self, frame):
        """Compact gesture reference panel on the right side."""
        h, w = frame.shape[:2]
        legend = [
            ("Open Palm",          "Play"),
            ("Closed Fist",        "Pause"),
            ("Index + Middle",     "Vol Up"),
            ("Ring + Pinky",       "Vol Down"),
            ("Pinky Only",         "Next"),
            ("All except Pinky",   "Previous"),
        ]
        px, py = w - 200, 80
        self._draw_rounded_rect(frame, px - 10, py - 20,
                                 px + 180, py + len(legend) * 26 + 10,
                                 10, COLOR_BLACK, alpha=0.5)
        cv2.putText(frame, "GESTURES", (px, py),
                    self.font_sm, 0.55, COLOR_YELLOW, 1, cv2.LINE_AA)
        for i, (gesture_name, action) in enumerate(legend):
            y = py + 22 + i * 26
            cv2.putText(frame, f"{gesture_name:<13} {action}",
                        (px, y), self.font_sm, 0.42, COLOR_WHITE, 1, cv2.LINE_AA)

    def draw_no_hand(self, frame):
        """Shown when no hand is detected."""
        h, w = frame.shape[:2]
        msg = "Show your hand to the camera"
        cv2.putText(frame, msg, (w//2 - 200, h//2),
                    self.font_sm, 0.85, COLOR_RED, 2, cv2.LINE_AA)

    def compute_fps(self, delta_t: float) -> float:
        """Rolling-average FPS over the last 30 frames."""
        if delta_t > 0:
            self.fps_buffer.append(1.0 / delta_t)
        if len(self.fps_buffer) > 30:
            self.fps_buffer.pop(0)
        return sum(self.fps_buffer) / max(len(self.fps_buffer), 1)


# ─────────────────────────────────────────────
#  CLASS: GestureController  (main app)
# ─────────────────────────────────────────────
class GestureController:
    """
    Orchestrates the webcam loop, hand detection, gesture recognition,
    action triggering, and HUD rendering.
    """

    def __init__(self):
        self.detector   = HandDetector(max_hands=MAX_HANDS)
        self.recognizer = GestureRecognizer()
        self.controller = ActionController(cooldown=COOLDOWN_SECONDS)
        self.hud        = HUD()

        # Open webcam
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        if not self.cap.isOpened():
            raise RuntimeError(
                f"Cannot open webcam at index {CAMERA_INDEX}. "
                "Try changing CAMERA_INDEX in the config."
            )

        # Disable PyAutoGUI fail-safe for smoother experience
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE    = 0.0

        self.prev_time = time.time()
        print("[INFO] YouTube Gesture Controller started.")
        print("[INFO] Press 'Q' or 'ESC' to quit.\n")

    # ── main loop ───────────────────────────
    def run(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("[WARN] Frame capture failed — retrying…")
                continue

            # Mirror the frame so it feels like a mirror
            frame = cv2.flip(frame, 1)

            # ── FPS calculation ──
            now         = time.time()
            delta_t     = now - self.prev_time
            self.prev_time = now
            fps = self.hud.compute_fps(delta_t)

            # ── Hand detection ──
            frame, results = self.detector.find_hands(frame, draw=True)
            landmarks      = self.detector.get_landmark_list(results, frame.shape)

            gesture      = "NONE"
            fingers      = [False] * 5
            action_fired = False

            if landmarks:
                # ── Finger state ──
                fingers = self.detector.fingers_up(landmarks)

                # ── Gesture recognition ──
                gesture = self.recognizer.recognize(fingers)

                # ── Trigger action ──
                action_fired = self.controller.trigger(gesture)

                # ── Reset tracker when hand is neutral ──
                if gesture == "NONE":
                    self.controller.reset_gesture()
            else:
                # No hand — reset so next gesture fires fresh
                self.controller.reset_gesture()
                self.hud.draw_no_hand(frame)

            # ── HUD overlays ──
            self.hud.draw_gesture_label(frame, gesture, action_fired)
            self.hud.draw_fps(frame, fps)
            self.hud.draw_finger_status(frame, fingers)
            self.hud.draw_legend(frame)

            # ── Show frame ──
            cv2.imshow("YouTube Gesture Controller  |  Q / ESC to quit", frame)

            # ── Key handling ──
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), ord("Q"), 27):   # 27 = ESC
                break

        self.cleanup()

    # ── cleanup ─────────────────────────────
    def cleanup(self):
        print("[INFO] Shutting down…")
        self.cap.release()
        cv2.destroyAllWindows()
        self.detector.hands.close()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = GestureController()
    app.run()
