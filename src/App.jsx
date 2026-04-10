import React, { useState, useEffect } from 'react';
import HandMouse from './components/HandMouse';
import { MousePointer2, Settings, BarChart3, Fingerprint, Zap } from 'lucide-react';

function App() {
  const [clickCount, setClickCount] = useState(0);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sliderValue, setSliderValue] = useState(50);
  const [showCamera, setShowCamera] = useState(true);
  const [cameraEnabled, setCameraEnabled] = useState(true);
  const [popupMessage, setPopupMessage] = useState(null);
  
  // Game State variables
  const [gameState, setGameState] = useState('idle');
  const [score, setScore] = useState(0);
  const [timeLeft, setTimeLeft] = useState(30);
  const [targetPos, setTargetPos] = useState({ x: 50, y: 50 });

  const startGame = () => {
    setScore(0);
    setTimeLeft(30);
    setGameState('playing');
    moveTarget();
  };

  const moveTarget = () => {
    setTargetPos({
      x: Math.floor(Math.random() * 80) + 10,
      y: Math.floor(Math.random() * 80) + 10
    });
  };

  const handleTargetClick = (e) => {
    e.stopPropagation();
    if (gameState === 'playing') {
      setScore(s => s + 1);
      moveTarget();
    }
  };

  useEffect(() => {
    let timer;
    if (gameState === 'playing' && timeLeft > 0) {
      timer = setTimeout(() => setTimeLeft(t => t - 1), 1000);
    } else if (gameState === 'playing' && timeLeft === 0) {
      setGameState('finished');
    }
    return () => clearTimeout(timer);
  }, [gameState, timeLeft]);

  const handleClick = (e) => {
    setClickCount((prev) => prev + 1);
  };

  return (
    <div className="app-container">
      {/* Background Shapes */}
      <div className="bg-shape shape-1"></div>
      <div className="bg-shape shape-2"></div>
      
      {/* Sidebar Navigation */}
      <nav className="glass-sidebar">
        <div className="logo">
          <Fingerprint size={32} className="logo-icon" />
          <span className="logo-text">NeuralCursor</span>
        </div>
        <ul className="nav-menu">
          <li className={activeTab === 'dashboard' ? 'active' : ''} onClick={() => setActiveTab('dashboard')}>
            <BarChart3 size={20} />
            <span>Dashboard</span>
          </li>
          <li className={activeTab === 'playground' ? 'active' : ''} onClick={() => setActiveTab('playground')}>
            <MousePointer2 size={20} />
            <span>Playground</span>
          </li>
          <li className={activeTab === 'settings' ? 'active' : ''} onClick={() => setActiveTab('settings')}>
            <Settings size={20} />
            <span>Settings</span>
          </li>
        </ul>
      </nav>

      {/* Main Content Area */}
      <main className="main-content">
        <header className="glass-header">
          <h1>Gesture-Based Virtual Mouse</h1>
          <div className="status-badge">
            <Zap size={16} /> System Active
          </div>
        </header>

        {activeTab === 'dashboard' && (
          <section className="dashboard-grid">
            <div className="glass-card stat-card interactive" onClick={handleClick}>
               <h3>Total Clicks</h3>
               <div className="stat-value">{clickCount}</div>
               <p>Pinch fingers to trigger a click event here.</p>
            </div>

            <div className="glass-card instruction-card">
              <h3>How to use</h3>
              <ul>
                <li><strong>Move:</strong> Move your index finger in view of the camera.</li>
                <li><strong>Click:</strong> Pinch your index finger and thumb together.</li>
              </ul>
            </div>
          </section>
        )}

        {activeTab === 'playground' && (
          <section className="dashboard-grid">
             <div className="glass-card canvas-card" style={{ gridColumn: '1 / -1', minHeight: '400px', position: 'relative', overflow: 'hidden' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <h3 style={{ margin: 0 }}>Virtual Mouse Aim Trainer</h3>
                {gameState !== 'idle' && (
                  <div style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>
                    <span style={{ color: '#4ade80', marginRight: '2rem' }}>Score: {score}</span>
                    <span style={{ color: '#ef4444' }}>Time: {timeLeft}s</span>
                  </div>
                )}
              </div>
              
              {gameState === 'idle' && (
                <div style={{ height: '350px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                  <MousePointer2 size={64} style={{ color: '#a855f7', marginBottom: '1rem' }} />
                  <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', marginBottom: '2rem', textAlign: 'center' }}>
                    Train your Neural Cursor accuracy!<br/>Pinch your fingers together to aggressively destroy the targets before time runs out.
                  </p>
                  <button onClick={startGame} style={{ background: 'var(--primary)', padding: '1rem 3rem', borderRadius: '50px', fontSize: '1.2rem', color: 'white', border: 'none', cursor: 'pointer', fontWeight: 'bold' }}>Start Game</button>
                </div>
              )}

              {gameState === 'playing' && (
                <div style={{ height: '350px', position: 'relative', background: 'rgba(0,0,0,0.2)', borderRadius: '12px' }}>
                  <div 
                    onClick={handleTargetClick}
                    style={{
                      position: 'absolute',
                      left: `${targetPos.x}%`,
                      top: `${targetPos.y}%`,
                      width: '60px',
                      height: '60px',
                      background: 'radial-gradient(circle, #ef4444 30%, transparent 35%, #ef4444 40%, transparent 45%, #ef4444 60%)',
                      borderRadius: '50%',
                      transform: 'translate(-50%, -50%)',
                      boxShadow: '0 0 15px rgba(239, 68, 68, 0.6)',
                      cursor: 'crosshair',
                      transition: 'top 0.2s ease-out, left 0.2s ease-out'
                    }}
                  />
                </div>
              )}

              {gameState === 'finished' && (
                <div style={{ height: '350px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                  <h2 style={{ fontSize: '3rem', margin: '0', color: '#4ade80' }}>{score} Targets Destroyed!</h2>
                  <p style={{ fontSize: '1.2rem', color: 'var(--text-secondary)', marginBottom: '2rem' }}>Tracking Hardware Calibration Complete!</p>
                  <button onClick={startGame} style={{ background: 'var(--primary)', padding: '1rem 3rem', borderRadius: '50px', fontSize: '1.2rem', color: 'white', border: 'none', cursor: 'pointer', fontWeight: 'bold' }}>Play Again</button>
                </div>
              )}
            </div>
          </section>
        )}

        {activeTab === 'settings' && (
          <section className="dashboard-grid">
            <div className="glass-card">
              <h3>Camera Display & Tracking Options</h3>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '1rem 0' }}>
                <span style={{ fontSize: '1.1rem', color: '#ef4444' }}><b>System Camera Power</b> (ON/OFF)</span>
                <label className="switch" style={{ cursor: 'pointer' }}>
                  <input type="checkbox" checked={cameraEnabled} onChange={(e) => setCameraEnabled(e.target.checked)} style={{ transform: 'scale(1.5)' }} />
                </label>
              </div>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Kills the webcam directly at a hardware level to stop AI tracking entirely.</p>
              
              <hr style={{ borderColor: 'var(--glass-border)', margin: '1rem 0' }} />

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '1rem 0' }}>
                <span style={{ fontSize: '1.1rem' }}>Show Camera Widget</span>
                <label className="switch" style={{ cursor: 'pointer' }}>
                  <input type="checkbox" checked={showCamera} onChange={(e) => setShowCamera(e.target.checked)} style={{ transform: 'scale(1.5)' }} />
                </label>
              </div>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Turn off the camera widget display for a cleaner UI.</p>
            </div>
            
            <div className="glass-card slider-card">
              <h3>Precision Active</h3>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '1rem 0' }}>
                <span style={{ fontSize: '1.1rem' }}>Maximum Accuracy Mode</span>
                <span style={{ color: '#4ade80', fontWeight: 'bold' }}>ON</span>
              </div>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>Python Computer Vision Engine is locked at 85% Confidence Threshold and Smoothing Factor 7 to ensure zero jitter pointing.</p>
            </div>
          </section>
        )}
      </main>

      {/* AI Camera Tracker */}
      <HandMouse showCamera={showCamera} cameraEnabled={cameraEnabled} />
    </div>
  );
}

export default App;
