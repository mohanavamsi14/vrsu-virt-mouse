import cv2
import mediapipe as mp
import pyautogui
import math
import numpy as np
import os
import urllib.request
import time

print("Setting up Strict State Machine Gesture Control...")
pyautogui.FAILSAFE = False 
screen_w, screen_h = pyautogui.size()

MODEL_PATH = "hand_landmarker.task"
if not os.path.exists(MODEL_PATH):
    print("Downloading Google MediaPipe Neural Network Models...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        MODEL_PATH
    )

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_tracking_confidence=0.95
)
landmarker = HandLandmarker.create_from_options(options)

frame_w, frame_h = 640, 480
box_margin_x, box_margin_y = 120, 100
box_w = frame_w - (2 * box_margin_x)
box_h = frame_h - (2 * box_margin_y)

cap = cv2.VideoCapture(0)
cap.set(3, frame_w)
cap.set(4, frame_h)

def calculate_distance(p1, p2):
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def get_fingers_up(hand_landmarks):
    fingers = []
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    wrist = hand_landmarks[0]
    for tip, pip in zip(tips, pips):
        tip_dist = calculate_distance(wrist, hand_landmarks[tip])
        pip_dist = calculate_distance(wrist, hand_landmarks[pip])
        if tip_dist > pip_dist:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

smooth_factor = 4
plocX, plocY = 0, 0
clocX, clocY = 0, 0

last_left_click = 0
last_right_click = 0
is_dragging = False
last_timestamp_ms = 0

print("VRSU Virtual Mouse is ACTVE.")
print("PRESS 'q' OR 'ESC' IN THE OPENCV WINDOW TO QUIT.")

while cap.isOpened():
    success, img = cap.read()
    if not success:
        continue
        
    img = cv2.flip(img, 1)
    cv2.rectangle(img, (box_margin_x, box_margin_y), (frame_w - box_margin_x, frame_h - box_margin_y), (255, 0, 255), 2)
                 
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    
    current_timestamp_ms = int(time.time() * 1000)
    if current_timestamp_ms <= last_timestamp_ms:
         current_timestamp_ms = last_timestamp_ms + 1
    last_timestamp_ms = current_timestamp_ms
    
    results = landmarker.detect_for_video(mp_image, current_timestamp_ms)
    
    gesture_state = "None"
    
    if results.hand_landmarks:
        hand_landmarks = results.hand_landmarks[0]
        fingers = get_fingers_up(hand_landmarks)
        
        index_tip = hand_landmarks[8]
        thumb_tip = hand_landmarks[4]
        middle_tip = hand_landmarks[12]
        wrist = hand_landmarks[0]
        middle_mcp = hand_landmarks[9]
        
        ix, iy = int(index_tip.x * frame_w), int(index_tip.y * frame_h)
        mx, my = int(middle_tip.x * frame_w), int(middle_tip.y * frame_h)
        
        reference_length = calculate_distance(wrist, middle_mcp)
        if reference_length == 0: reference_length = 0.001
        
        dist_left_click = calculate_distance(index_tip, thumb_tip) / reference_length
        
        mapped_x = np.interp(ix, (box_margin_x, frame_w - box_margin_x), (0, screen_w))
        mapped_y = np.interp(iy, (box_margin_y, frame_h - box_margin_y), (0, screen_h))
        
        if plocX == 0 and plocY == 0:
            plocX = mapped_x
            plocY = mapped_y
        
        clocX = plocX + (mapped_x - plocX) / smooth_factor
        clocY = plocY + (mapped_y - plocY) / smooth_factor
        
        clocX = np.clip(clocX, 1, screen_w - 2)
        clocY = np.clip(clocY, 1, screen_h - 2)
        
        # Strict Drag Release Safeguard
        if fingers != [0, 0, 0, 0] and is_dragging:
            pyautogui.mouseUp(button='left', _pause=False)
            is_dragging = False
            
        # --- 1. LEFT CLICK (🤏) ---
        if dist_left_click < 0.25:
            gesture_state = "LEFT CLICK (Pinch 🤏)"
            cv2.circle(img, (ix, iy), 15, (0, 255, 0), cv2.FILLED)
            if time.time() - last_left_click > 0.5:
                pyautogui.click(button='left', _pause=False)
                last_left_click = time.time()
            try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
            except Exception: pass

        # --- 2. DRAG (✊) ---
        elif fingers == [0, 0, 0, 0]:
            gesture_state = "DRAG (Fist ✊)"
            cv2.circle(img, (ix, iy), 15, (0, 165, 255), cv2.FILLED)
            if not is_dragging:
                pyautogui.mouseDown(button='left', _pause=False)
                is_dragging = True
            try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
            except Exception: pass
            
        # --- 3. IDLE (🖐️) ---
        elif fingers == [1, 1, 1, 1]:
            gesture_state = "IDLE (Stop 🖐️)"
            cv2.circle(img, (ix, iy), 15, (100, 100, 100), cv2.FILLED)
            
        # --- 4. RIGHT CLICK (✌️) ---
        elif fingers == [1, 1, 0, 0]:
            gesture_state = "RIGHT CLICK (✌️)"
            cv2.circle(img, (ix, iy), 15, (0, 0, 255), cv2.FILLED)
            cv2.circle(img, (mx, my), 15, (0, 0, 255), cv2.FILLED)
            if time.time() - last_right_click > 1.0:
                pyautogui.click(button='right', _pause=False)
                last_right_click = time.time()
            try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
            except Exception: pass
                
        # --- 5. MOVE (☝️) ---
        elif fingers == [1, 0, 0, 0]:
            gesture_state = "MOVE (☝️)"
            cv2.circle(img, (ix, iy), 10, (255, 0, 0), cv2.FILLED)
            try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
            except Exception: pass

        plocX, plocY = clocX, clocY
        
    else:
        # Failsafe release drag if hand leaves camera view
        if is_dragging:
            pyautogui.mouseUp(button='left', _pause=False)
            is_dragging = False

    # Status UI Rendering
    cv2.putText(img, f"STATE: {gesture_state}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    if results.hand_landmarks:
        cv2.putText(img, f"RAW FINGERS (I,M,R,P): {fingers}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
    cv2.imshow("VRSU Project: Native Python Gestures", img)
    
    key = cv2.waitKey(1) & 0xFF
    if key == 27 or key == ord('q'):
        if is_dragging:
            pyautogui.mouseUp(button='left')
        break

cap.release()
cv2.destroyAllWindows()
print("Process Terminated Successfully.")
