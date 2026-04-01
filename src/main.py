import math
import time

import cv2
import mediapipe as mp
import pyautogui


# Camera and tracking configuration
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
FRAME_MARGIN = 120
SMOOTHING = 5
CLICK_COOLDOWN_SECONDS = 0.35
LEFT_CLICK_DISTANCE = 35
RIGHT_CLICK_DISTANCE = 32


mp_hands = mp.solutions.hands


def distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def map_to_screen(x, y, screen_width, screen_height):
    x = max(FRAME_MARGIN, min(CAMERA_WIDTH - FRAME_MARGIN, x))
    y = max(FRAME_MARGIN, min(CAMERA_HEIGHT - FRAME_MARGIN, y))

    mapped_x = int((x - FRAME_MARGIN) / (CAMERA_WIDTH - 2 * FRAME_MARGIN) * screen_width)
    mapped_y = int((y - FRAME_MARGIN) / (CAMERA_HEIGHT - 2 * FRAME_MARGIN) * screen_height)

    return mapped_x, mapped_y


def run():
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0

    screen_width, screen_height = pyautogui.size()
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    if not cap.isOpened():
        raise RuntimeError("Unable to open webcam.")

    prev_x, prev_y = 0, 0
    last_click_time = 0.0
    last_right_click_time = 0.0

    with mp_hands.Hands(
        model_complexity=0,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    ) as hands:
        while True:
            ok, frame = cap.read()
            if not ok:
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

            cv2.rectangle(
                frame,
                (FRAME_MARGIN, FRAME_MARGIN),
                (CAMERA_WIDTH - FRAME_MARGIN, CAMERA_HEIGHT - FRAME_MARGIN),
                (255, 180, 70),
                2,
            )

            if result.multi_hand_landmarks:
                hand = result.multi_hand_landmarks[0]
                lm = hand.landmark

                index_tip = (int(lm[8].x * CAMERA_WIDTH), int(lm[8].y * CAMERA_HEIGHT))
                thumb_tip = (int(lm[4].x * CAMERA_WIDTH), int(lm[4].y * CAMERA_HEIGHT))
                middle_tip = (int(lm[12].x * CAMERA_WIDTH), int(lm[12].y * CAMERA_HEIGHT))

                target_x, target_y = map_to_screen(index_tip[0], index_tip[1], screen_width, screen_height)
                cur_x = prev_x + (target_x - prev_x) / SMOOTHING
                cur_y = prev_y + (target_y - prev_y) / SMOOTHING

                try:
                    pyautogui.moveTo(cur_x, cur_y)
                except pyautogui.FailSafeException:
                    break

                prev_x, prev_y = cur_x, cur_y

                now = time.time()
                thumb_index = distance(thumb_tip, index_tip)
                thumb_middle = distance(thumb_tip, middle_tip)

                if thumb_index < LEFT_CLICK_DISTANCE and now - last_click_time > CLICK_COOLDOWN_SECONDS:
                    pyautogui.click(button="left")
                    last_click_time = now

                if thumb_middle < RIGHT_CLICK_DISTANCE and now - last_right_click_time > CLICK_COOLDOWN_SECONDS:
                    pyautogui.click(button="right")
                    last_right_click_time = now

                cv2.circle(frame, index_tip, 8, (0, 255, 0), cv2.FILLED)
                cv2.circle(frame, thumb_tip, 8, (0, 180, 255), cv2.FILLED)
                cv2.circle(frame, middle_tip, 8, (255, 120, 0), cv2.FILLED)

                cv2.putText(
                    frame,
                    f"L-pinch: {thumb_index:.1f}  R-pinch: {thumb_middle:.1f}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (240, 240, 240),
                    2,
                )

            cv2.putText(
                frame,
                "Move: index finger | Left click: thumb-index pinch | Right click: thumb-middle pinch",
                (20, CAMERA_HEIGHT - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (200, 230, 255),
                2,
            )
            cv2.imshow("Gesture Touchpad", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
