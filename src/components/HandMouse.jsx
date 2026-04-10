import React, { useEffect, useRef, useState } from 'react';
import { io } from 'socket.io-client';

export default function HandMouse({ showCamera, cameraEnabled }) {
  const [serverStatus, setServerStatus] = useState('Initializing Stable Hardware Rollback...');
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const socketRef = useRef(null);
  const streamRef = useRef(null);
  
  useEffect(() => {
    if (!cameraEnabled) {
      setServerStatus('SYSTEM OFFLINE: Hardware Power Cut');
      return;
    }

    socketRef.current = io('http://localhost:8000', {
      transports: ['websocket'],
      upgrade: false
    });
    
    socketRef.current.on('connect', () => {
      setServerStatus('AI Engine Linked. Tracking React Frames.');
    });
    socketRef.current.on('disconnect', () => {
      setServerStatus('Connection Offline. Waiting...');
    });
    // Latency Sync Trigger
    let isProcessingFrame = false;

    socketRef.current.on('tracking_update', (data) => {
      setServerStatus(data.state || 'AI Engine Linked. Tracking React Frames.');
      isProcessingFrame = false;
    });
    
    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480, frameRate: { ideal: 30 } }
        });
        streamRef.current = stream;
        if (videoRef.current) {
            videoRef.current.srcObject = stream;
            videoRef.current.play();
        }
      } catch (err) {
         setServerStatus(`Camera Blocked: ${err.message}`);
      }
    };
    
    startCamera();
    
    const sendFrame = () => {
        if (!cameraEnabled || !videoRef.current || !canvasRef.current || !socketRef.current || isProcessingFrame) return;
        isProcessingFrame = true;
        
        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');
        canvas.width = 640;
        canvas.height = 480;
        ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
        const base64Frame = canvas.toDataURL('image/jpeg', 0.60);
        socketRef.current.emit('video_frame', base64Frame);
    };
    
    const workerBlob = new Blob([`
      let timer;
      self.onmessage = function(e) {
        if (e.data === 'start') timer = setInterval(() => self.postMessage('tick'), 15);
        if (e.data === 'stop') clearInterval(timer);
      }
    `], { type: 'application/javascript' });
    
    const worker = new Worker(URL.createObjectURL(workerBlob));
    worker.onmessage = () => sendFrame();
    worker.postMessage('start');
    
    return () => {
        worker.postMessage('stop');
        worker.terminate();
        if (socketRef.current) socketRef.current.disconnect();
        if (streamRef.current) streamRef.current.getTracks().forEach(t => t.stop());
    };
  }, [cameraEnabled]);
  
  return (
    <>
      <div 
        className="camera-widget group" 
        style={{ 
          visibility: showCamera ? 'visible' : 'hidden', 
          opacity: showCamera ? 1 : 0, 
          transition: 'visibility 0.3s, opacity 0.3s ease-in-out',
          pointerEvents: showCamera ? 'auto' : 'none'
        }}
      >
        {!cameraEnabled && <div className="camera-loading">Hardware Disabled</div>}
        <video 
          ref={videoRef} 
          className="video-feed ready" 
          muted 
          playsInline
        />
        <canvas ref={canvasRef} style={{ display: 'none' }} />
        <div className="camera-badge">{serverStatus}</div>
      </div>
    </>
  );
}
