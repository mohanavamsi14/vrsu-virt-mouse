import base64
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import socketio
import asyncio
import pyautogui
import fastapi
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import time
import sys
import os
import multiprocessing

# Safe absolute path generation for executable packaging (`sys._MEIPASS` is natively created locally by PyInstaller to hold compressed assets!)
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
        return os.path.join(base_path, relative_path)
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
        # If running from python_backend natively
        if relative_path == "dist":
            return os.path.join(base_path, "..", "dist")
        return os.path.join(base_path, relative_path)

pyautogui.FAILSAFE = False

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

MODEL_PATH = resource_path("hand_landmarker.task")
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_tracking_confidence=0.95
)
landmarker = HandLandmarker.create_from_options(options)

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = fastapi.FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

dist_folder = resource_path("dist")
app.mount("/", StaticFiles(directory=dist_folder, html=True), name="static")

socket_app = socketio.ASGIApp(sio, app)

# Global State
smooth_factor = 4 # Reverted to perfectly balanced tracking physics
plocX, plocY = 0, 0
last_left_click = 0
last_right_click = 0
is_dragging = False
last_timestamp_ms = 0

@sio.on('video_frame')
async def handle_video_frame(sid, data):
    global plocX, plocY, last_left_click, last_right_click, is_dragging, last_timestamp_ms
    
    try:
        current_time = time.time()
        image_data = base64.b64decode(data.split(",")[1])
        np_arr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        img = cv2.flip(img, 1)

        frame_h, frame_w, _ = img.shape
        screen_w, screen_h = pyautogui.size()
        box_margin_x, box_margin_y = 120, 100 

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Flawless Anti-Crash SocketIO Timestamp Simulation
        current_timestamp_ms = int(time.time() * 1000)
        if current_timestamp_ms <= last_timestamp_ms:
             current_timestamp_ms = last_timestamp_ms + 1
        last_timestamp_ms = current_timestamp_ms
        
        results = landmarker.detect_for_video(mp_image, current_timestamp_ms)
        gesture_state = "None"
        
        if results.hand_landmarks:
            landmarks = results.hand_landmarks[0]
            
            ix, iy = int(landmarks[8].x * frame_w), int(landmarks[8].y * frame_h)
            mx, my = int(landmarks[12].x * frame_w), int(landmarks[12].y * frame_h)
            
            mapped_x = np.interp(ix, (box_margin_x, frame_w - box_margin_x), (0, screen_w))
            mapped_y = np.interp(iy, (box_margin_y, frame_h - box_margin_y), (0, screen_h))
            
            clocX = plocX + (mapped_x - plocX) / smooth_factor
            clocY = plocY + (mapped_y - plocY) / smooth_factor
            
            clocX = np.clip(clocX, 1, screen_w - 2)
            clocY = np.clip(clocY, 1, screen_h - 2)
            
            safe_x = int(clocX)
            safe_y = int(clocY)
            
            finger_tips = [8, 12, 16, 20]
            finger_base_mcp = [5, 9, 13, 17] # Base knuckles provide a massive mathematical gap, granting innate Hand Tilt immunity!
            fingers = []
            
            for tip, mcp in zip(finger_tips, finger_base_mcp):
                if landmarks[tip].y < landmarks[mcp].y:
                    fingers.append(1)
                else:
                    fingers.append(0)
            
            thumb_tip = landmarks[4]
            index_tip = landmarks[8]
            dist_left_click = np.hypot(thumb_tip.x - index_tip.x, thumb_tip.y - index_tip.y)
            
            hand_size = np.hypot(landmarks[5].x - landmarks[0].x, landmarks[5].y - landmarks[0].y) 
            normalized_pinch = (dist_left_click / hand_size) if hand_size > 0 else 1.0
            is_pinch = normalized_pinch < 0.45 
            
            # Smart biologically-tolerant gesture parsing (ignoring pinky mis-reads for extreme human accuracy)
            index_up = fingers[0] == 1
            middle_up = fingers[1] == 1
            ring_up = fingers[2] == 1
            pinky_up = fingers[3] == 1 # Added Pinky detection for Scroll mechanics
            
            # Force Drag Release safely if we drop the physical Fist shape 
            if not (index_up == False and middle_up == False and ring_up == False) and is_dragging:
                pyautogui.mouseUp(button='left', _pause=False)
                is_dragging = False
                
            # --- 1. DRAG (✊) ---
            # Prioritized FIST massively over PINCH! When you make a fist, thumb squishes to index. We CANNOT trigger Pinch accidentally here!
            if index_up == False and middle_up == False and ring_up == False:
                gesture_state = "DRAG (Fist ✊)"
                if not is_dragging:
                    pyautogui.mouseDown(button='left', _pause=False)
                    is_dragging = True
                try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
                except Exception: pass

            # --- 2. LEFT CLICK (🤏) ---
            elif is_pinch:
                gesture_state = "LEFT CLICK (Pinch 🤏)"
                if current_time - last_left_click > 0.5:
                    pyautogui.click(button='left', _pause=False)
                    last_left_click = current_time
                try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
                except Exception: pass
                
            # --- 3. IDLE (🖐️) ---
            elif index_up == True and middle_up == True and ring_up == True:
                gesture_state = "IDLE (Stop 🖐️)"
                
            # --- 4. RIGHT CLICK (✌️) ---
            elif index_up == True and middle_up == True and ring_up == False:
                gesture_state = "RIGHT CLICK"
                if current_time - last_right_click > 1.0:
                    pyautogui.click(button='right', _pause=False)
                    last_right_click = current_time
                    
            # --- 5. SCROLL (🤘) ---
            elif index_up == True and middle_up == False and ring_up == False and pinky_up == True:
                gesture_state = "SCROLL"
                delta_y = clocY - plocY
                if abs(delta_y) > 2:
                    try: pyautogui.scroll(int(-delta_y * 25))
                    except Exception: pass
                    
            # --- 6. MOVE (☝️) ---
            elif index_up == True and middle_up == False:
                gesture_state = "MOVE"
                try: pyautogui.moveTo(safe_x, safe_y, _pause=False)
                except Exception: pass

            plocX, plocY = clocX, clocY

        await sio.emit('tracking_update', {"state": gesture_state})

    except Exception as e:
        print(f"Error processing frame strictly: {e}")

if __name__ == '__main__':
    import uvicorn
    multiprocessing.freeze_support()
    uvicorn.run(socket_app, host="0.0.0.0", port=8000, log_level="info")
