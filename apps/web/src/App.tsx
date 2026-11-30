
import { useState } from "react";
import "./App.css";
import RavenshollowGame from "./game/RavenshollowGame";
type Panel = "briefing" | "settings" | "about" | null;

function App() {
  const [panel, setPanel] = useState<Panel>(null);
  const [muted, setMuted] = useState(true);
  const [volume, setVolume] = useState(65);
  const [started, setStarted] = useState(false);
  if (started) {
    return <RavenshollowGame onExit={() => setStarted(false)} />;
  }
  return (
    <main className="game-screen">
      <div className="sky-glow" />
      <div className="moon" />
      <div className="mountains" />
      <div className="mansion">
        <div className="mansion-roof" />
        <div className="mansion-body">
          <div className="mansion-window window-one" />
          <div className="mansion-window window-two" />
          <div className="mansion-window window-three" />
          <div className="mansion-door" />
        </div>
      </div>
      <div className="foreground" />
      <div className="rain-layer" />
      <div className="vignette" />

      <header className="top-bar">
        <div className="brand">
          <span className="brand-symbol">C</span>
          <span>CASE ZERO</span>
        </div>
        <div className="top-right">
          <span className="status-dot" />
          <span className="status-text">INVESTIGATION DIVISION</span>
          <span className="top-divider" />
          <span className="version">EDITION 001</span>
        </div>
      </header>

      <section className="hero-content">
        <p className="eyebrow">
          <span className="eyebrow-line" />
          AN INTERACTIVE DETECTIVE EXPERIENCE
        </p>

        <h1>
          CASE
          <span>ZERO</span>
        </h1>

        <div className="title-rule">
          <span />
          <small>THE TRUTH IS NEVER WHAT IT SEEMS</small>
          <span />
        </div>

        <p className="hero-description">
          Every crime has a story.
          <br />
          Every clue has a purpose.
          <br />
          <strong>Can you uncover the truth?</strong>
        </p>

        <div className="menu-actions">
          <button
            className="primary-button"
            onClick={() => setPanel("briefing")}
          >
            <span className="play-icon">▶</span>
            <span>ENTER INVESTIGATION</span>
            <span className="button-arrow">↗</span>
          </button>

          <button
            className="secondary-button"
            onClick={() => setPanel("settings")}
          >
            <span>⚙</span> SETTINGS
          </button>

          <button
            className="secondary-button"
            onClick={() => setPanel("about")}
          >
            <span>◇</span> ABOUT
          </button>
        </div>
      </section>

      <div className="case-stamp">
        <span className="stamp-label">CURRENT FILE</span>
        <strong>001</strong>
        <span className="stamp-line" />
        <span className="stamp-name">THE LAST</span>
        <span className="stamp-name">GUEST</span>
        <span className="stamp-status">CLASSIFIED CASE FILE</span>
      </div>

      <footer className="bottom-bar">
        <span>© 2026 CASE ZERO STUDIOS</span>
        <span className="bottom-center">OBSERVE · INVESTIGATE · DEDUCE</span>
        <span className="sound-control">
          <button
            onClick={() => setMuted(!muted)}
            aria-label="Toggle sound"
          >
            {muted ? "♪ OFF" : "♪ ON"}
          </button>
        </span>
      </footer>

      {panel && (
        <div className="modal-backdrop" onClick={() => setPanel(null)}>
          <section
            className="modal-panel"
            onClick={(event) => event.stopPropagation()}
          >
            <button
              className="modal-close"
              onClick={() => setPanel(null)}
              aria-label="Close"
            >
              ×
            </button>

            {panel === "briefing" && (
              <>
                <p className="modal-eyebrow">CASE FILE 001 / CLASSIFIED</p>
                <h2>THE LAST GUEST</h2>
                <div className="modal-rule" />
                <p>
                  At 11:47 PM, a blackout lasts 73 seconds at Ravenshollow
                  Estate. Alexander Voss disappears. No body is found.
                </p>
                <p>
                  Five guests have secrets connected to an archive fire
                  that killed Clara Voss eighteen years earlier. Search
                  the estate and preserve every clue.
                </p>
                <div className="briefing-details">
                  <span>LOCATION <strong>RAVENSHOLLOW ESTATE</strong></span>
                  <span>STATUS <strong>OPEN INVESTIGATION</strong></span>
                  <span>DIFFICULTY <strong>CLASSIFIED</strong></span>
                </div>
                <button
                  className="primary-button modal-action"
                  onClick={() => {
                    setPanel(null);
                    setStarted(true);
                  }}
                >
                  <span>ACKNOWLEDGE BRIEFING</span>
                  <span className="button-arrow">↗</span>
                </button>
                <small className="modal-note">
                  Explore Ravenshollow Estate, inspect evidence and uncover why Alexander Voss disappeared.
                </small>
              </>
            )}

            {panel === "settings" && (
              <>
                <p className="modal-eyebrow">SYSTEM CONFIGURATION</p>
                <h2>SETTINGS</h2>
                <div className="modal-rule" />
                <div className="setting-row">
                  <label htmlFor="volume">MASTER VOLUME</label>
                  <strong>{volume}%</strong>
                </div>
                <input
                  id="volume"
                  type="range"
                  min="0"
                  max="100"
                  value={volume}
                  onChange={(event) => setVolume(Number(event.target.value))}
                />
                <div className="setting-row">
                  <label>SOUND STATUS</label>
                  <button
                    className="setting-toggle"
                    onClick={() => setMuted(!muted)}
                  >
                    {muted ? "MUTED" : "ENABLED"}
                  </button>
                </div>
                <p className="modal-note">
                  Audio playback will be connected to the game audio engine later.
                </p>
              </>
            )}

            {panel === "about" && (
              <>
                <p className="modal-eyebrow">BEHIND THE INVESTIGATION</p>
                <h2>ABOUT CASE ZERO</h2>
                <div className="modal-rule" />
                <p>
                  CASE ZERO is a cinematic detective investigation
                  experience. Explore crime scenes, collect evidence,
                  question suspects and reconstruct the truth.
                </p>
                <p>
                  Your observations matter. Your deductions decide
                  the outcome.
                </p>
                <p className="modal-note">A NEW INVESTIGATION BEGINS SOON.</p>
              </>
            )}
          </section>
        </div>
      )}
    </main>
  );
}

export default App;

