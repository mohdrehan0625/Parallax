import time


class VisionController:
    def __init__(self, tracker, classifier, actions, state, config):
        self.tracker = tracker
        self.classifier = classifier
        self.actions = actions
        self.state = state
        self.config = config
        self.drag_active = False
        self.prev_anchor = None
        self.last_click = 0.0
        self.fist_started = None
        self.last_toggle = 0.0

    def run(self, stop_event):
        import cv2
        cap = cv2.VideoCapture(self.config.CAMERA_ID)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.FRAME_HEIGHT)
        if not cap.isOpened():
            raise RuntimeError(f"Camera {self.config.CAMERA_ID} could not be opened")

        try:
            while not stop_event.is_set():
                success, frame = cap.read()
                if not success:
                    time.sleep(0.05)
                    continue
                frame = cv2.flip(frame, 1)

                gesture = "IDLE"
                landmarks = None
                try:
                    result = self.tracker.process(frame)
                    if result.hand_landmarks:
                        landmarks = result.hand_landmarks[0]
                        self.tracker.draw(frame, landmarks)
                        gesture, meta = self.classifier.classify(landmarks)
                        if self.state.vision_enabled():
                            self._apply_gesture(frame, gesture, landmarks)
                        else:
                            gesture = "VISION PAUSED"
                            self.prev_anchor = None
                    else:
                        self.prev_anchor = None
                except Exception as exc:
                    cv2.putText(frame, f"Vision error: {exc}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                status = "ON" if self.state.vision_enabled() else "OFF"
                cv2.putText(frame, f"Vision: {status} | Gesture: {gesture}", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 180), 2)
                cv2.imshow("Parallax Vision", frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    stop_event.set()
        finally:
            if self.drag_active:
                self.actions.release_drag()
            cap.release()
            cv2.destroyAllWindows()

    def _apply_gesture(self, frame, gesture, landmarks):
        now = time.monotonic()
        anchor = landmarks[5]

        if gesture == "FIST":
            if self.fist_started is None:
                self.fist_started = now
            elif now - self.fist_started >= self.config.FIST_TOGGLE_SECONDS:
                if now - self.last_toggle >= 2.0:
                    enabled = self.state.toggle_vision()
                    self.last_toggle = now
                    self.fist_started = None
                    print(f"[Vision] {'enabled' if enabled else 'paused'} by fist gesture")
        else:
            self.fist_started = None

        if gesture == "MOVE" and self.prev_anchor is not None:
            dx = anchor.x - self.prev_anchor.x
            dy = anchor.y - self.prev_anchor.y
            if abs(dx) + abs(dy) > 0.002:
                screen_w, screen_h = self.actions.screen_size()
                self.actions.move(dx * screen_w * 2.5, dy * screen_h * 2.5, relative=True)

        if gesture == "LEFT_CLICK" and now - self.last_click >= self.config.CLICK_COOLDOWN:
            self.actions.click("left")
            self.last_click = now
        elif gesture == "RIGHT_CLICK" and now - self.last_click >= self.config.CLICK_COOLDOWN:
            self.actions.right_click()
            self.last_click = now

        if gesture == "SCROLL":
            if hasattr(self, "last_scroll_y"):
                dy = anchor.y - self.last_scroll_y
                if abs(dy) > 0.008:
                    self.actions.scroll(int(-dy * self.config.SCROLL_SCALE))
            self.last_scroll_y = anchor.y
        elif hasattr(self, "last_scroll_y"):
            del self.last_scroll_y

        self.prev_anchor = anchor