import cv2
import mediapipe as mp
import pyautogui
import time
import os

vidCap = cv2.VideoCapture(0)
mpHand = mp.solutions.hands
draw = mp.solutions.drawing_utils

FINGER_TIPS = [8, 12, 16, 20]
preFingerCount = None
init_start = False

hand = mpHand.Hands(
    max_num_hands=1,
    static_image_mode=False,
)

def getFingerCount(landmarks):
    count = 0
    for tip in FINGER_TIPS:
        if landmarks[tip].y < landmarks[tip - 2].y:
            count += 1
    return count

def calculate_distance(p1, p2):
    return ((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2) ** 0.5

def change_brightness(action):
    # Windows brightness control using powershell
    if action == "up":
        os.system('powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, ((Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness + 10))')
    elif action == "down":
        os.system('powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, ((Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness - 10))')

def show_options(frame, fingerCount):
    cv2.putText(frame, f"Fingers Up: {fingerCount}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 3)

    action_text = {
        0: "Play/Pause",
        1: "5 sec prev",
        2: "5 sec next",
        3: "Mute",          
        4: "Play/Pause",
        5: "Close Tab"
    }

    if fingerCount in action_text:
        cv2.putText(frame, f"Action: {action_text[fingerCount]}", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

if not vidCap.isOpened():
    print("Error: Could not open device camera.")
    exit()

while vidCap.isOpened():
    end_time = time.time()
    ret, frame = vidCap.read()
    frame = cv2.flip(frame, 1)

    rgbFrame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    res = hand.process(rgbFrame)

    if res.multi_hand_landmarks:
        handLandmarks = res.multi_hand_landmarks[0]
        draw.draw_landmarks(frame, handLandmarks, mpHand.HAND_CONNECTIONS)
        landmarks = handLandmarks.landmark
        fingerCount = getFingerCount(landmarks)

        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        distance = calculate_distance(thumb_tip, index_tip)
        print("Distance: ", distance)

        # Zoom In/Out gesture (distance between thumb and index)
        if distance > 0.2:  # Zoom out (brightness up)
            change_brightness("up")
            cv2.putText(frame, "Brightness Up", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        elif distance < 0.1:  # Zoom in (brightness down)
            change_brightness("down")
            cv2.putText(frame, "Brightness Down", (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        if fingerCount != preFingerCount:
            if not init_start:
                init_start = True
                start_time = time.time()
            elif (end_time - start_time > 3):
                print("Time: ", end_time - start_time)
                print("Finger Count: ", fingerCount)
                preFingerCount = fingerCount
                print("Pre Finger Count: ", preFingerCount)

                if fingerCount == 4:
                    pyautogui.press("space")
                    print("Play/Pause")
                elif fingerCount == 1:
                    pyautogui.hotkey('left')
                    print("Previous --")
                elif fingerCount == 2:
                    pyautogui.hotkey("right")
                    print("Next ++")
                elif fingerCount == 3:
                    pyautogui.press("m")
                    print("Mute 🔇")
                elif fingerCount == 5:
                    pyautogui.hotkey('ctrl', 'w')  # Close tab
                    print("Tab Closed ❌")
        show_options(frame, fingerCount)
    else:
        init_start = False

    cv2.imshow("Gesture Media Controller", frame)

    if cv2.waitKey(1) == 27:
        vidCap.release()
        cv2.destroyAllWindows()
        break
        