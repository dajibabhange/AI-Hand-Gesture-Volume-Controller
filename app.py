"""
AI Hand Gesture Volume Controller
Use the distance between your thumb tip and index fingertip to control
Windows master volume.

Run: python app.py
Press Q in the camera window to quit.
"""

import sys
import math

import cv2
import mediapipe as mp
import numpy as np

# pycaw controls Windows audio. This project is designed for Windows.
try:
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
except ImportError:
    print("Audio libraries are missing. Run: pip install -r requirements.txt")
    sys.exit(1)


def get_volume_controller():
    """Connect to the default Windows playback device."""
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(
        IAudioEndpointVolume._iid_, CLSCTX_ALL, None
    )
    return cast(interface, POINTER(IAudioEndpointVolume))


def main():
    try:
        volume = get_volume_controller()
    except Exception as error:
        print("Could not connect to the Windows audio device.")
        print("Check that a playback device is available.")
        print("Details:", error)
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found. Check your webcam and try again.")
        return

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    # Thumb tip = landmark 4; index fingertip = landmark 8.
    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    ) as hands:
        print("Hand Gesture Volume Controller is running.")
        print("Move your thumb and index finger closer/farther to change volume.")
        print("Press Q in the camera window to exit.")

        while True:
            success, frame = cap.read()
            if not success:
                print("Could not read a frame from the camera.")
                break

            # Mirror the camera view so movement feels natural.
            frame = cv2.flip(frame, 1)
            height, width, _ = frame.shape

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)

            current_volume = volume.GetMasterVolumeLevelScalar()
            volume_percent = int(current_volume * 100)

            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_draw.draw_landmarks(
                    frame, hand_landmarks, mp_hands.HAND_CONNECTIONS
                )

                thumb = hand_landmarks.landmark[4]
                index = hand_landmarks.landmark[8]

                x1, y1 = int(thumb.x * width), int(thumb.y * height)
                x2, y2 = int(index.x * width), int(index.y * height)

                # Euclidean distance in camera pixels.
                distance = math.hypot(x2 - x1, y2 - y1)

                # Map finger distance to a volume percentage.
                new_volume = float(np.interp(distance, [30, 200], [0.0, 1.0]))
                new_volume = max(0.0, min(1.0, new_volume))
                volume.SetMasterVolumeLevelScalar(new_volume, None)
                volume_percent = int(new_volume * 100)

                # Draw the distance line and fingertip markers.
                cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 255), 3)
                cv2.circle(frame, (x1, y1), 9, (255, 0, 255), cv2.FILLED)
                cv2.circle(frame, (x2, y2), 9, (255, 0, 255), cv2.FILLED)

                cv2.putText(
                    frame, f"Distance: {int(distance)} px",
                    (10, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (255, 255, 255), 2
                )
            else:
                cv2.putText(
                    frame, "Show one hand to the camera",
                    (10, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (0, 220, 255), 2
                )

            # Volume percentage and simple HUD bar.
            cv2.putText(
                frame, f"Volume: {volume_percent}%",
                (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                (0, 255, 0), 2
            )
            bar_x, bar_y, bar_width, bar_height = 10, 95, 220, 20
            cv2.rectangle(
                frame, (bar_x, bar_y),
                (bar_x + bar_width, bar_y + bar_height),
                (255, 255, 255), 2
            )
            fill_width = int(bar_width * volume_percent / 100)
            cv2.rectangle(
                frame, (bar_x, bar_y),
                (bar_x + fill_width, bar_y + bar_height),
                (0, 255, 0), cv2.FILLED
            )

            cv2.putText(
                frame, "Press Q to quit",
                (10, height - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2
            )

            cv2.imshow("AI Hand Gesture Volume Controller", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()
    print("Project closed.")


if __name__ == "__main__":
    main()
