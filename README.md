# VRSU Gesture-Based Virtual Mouse

A high-precision, AI-powered virtual mouse system that replaces your physical mouse with hand gestures using your webcam. Built with a modern React Dashboard and a robust Python backend leveraging Google's MediaPipe Neural Networks.

## ✨ Key Features
- **Native OS Control:** Move your cursor, left-click, right-click, and scroll natively at the operating system level entirely via hand gestures.
- **High-Precision AI Tracking:** Built dynamically on Google MediaPipe with tuned Exponential Moving Average smoothing algorithms to eliminate jitter and give razor-sharp precision pointing.
- **System Hard-Stops & Hotkeys:** Includes background running capabilities with global shortcuts (`Ctrl+Alt+C` to pause camera, `Ctrl+Alt+Q` to quit) for privacy and efficiency.
- **Glassmorphism Web Dashboard:** A sleek, fully interactive React (Vite) User Interface with precision sliders, interactive test elements, and total camera hardware controls.
- **Ultra-low Latency:** Uses WebSockets to stream compressed webcam frames between your browser and the Python backbone, ensuring real-time reaction speeds.

## 🛠 Prerequisites
You need NodeJS (`npm`) and `python 3.9+` installed on your machine.
Make sure you have your dependencies installed:

**Python Backend**
```bash
cd python_backend
pip install -r requirements.txt
```

**React Web App**
```bash
npm install
```

## 🚀 How to Run the Application

The system requires both the Web UI and the AI backend running simultaneously for the Dashboard experience. 

1. **Start the Python Core (Terminal 1):**
```bash
cd python_backend
python app.py
```
*(This starts the WebSocket server on Port 8000 handling all AI tracking calculations)*

2. **Start the React UI (Terminal 2):**
```bash
npm run dev
```
*(Open the provided localhost link in your browser to access the dashboard)*

### 🎮 Standalone Mode / Background App
If you do not want to use the Web Dashboard and just want the mouse to run silently in the background:
```bash
cd python_backend
python virtual_mouse.py
```

### ✋ Gestures
*   **Move:** Stick out your **Index Finger** and move it around.
*   **Left Click:** Pinch your **Index Finger** and **Thumb** together.
*   **Right Click:** Pinch your **Middle Finger** and **Thumb** together.
*   **Scroll:** Hold your **Index** and **Middle Finger** up together and move up/down.
"# vrsu-virt-mouse" 
