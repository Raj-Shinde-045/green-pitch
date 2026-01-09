'use client';

import { useState } from 'react';

// Types
type Schedule = Record<string, string[]>;

export default function Home() {
  // State for Generation
  const [teamName, setTeamName] = useState('My Team');
  const [weakness, setWeakness] = useState('Defense');
  const [duration, setDuration] = useState(4);
  const [loadingSchedule, setLoadingSchedule] = useState(false);
  const [schedule, setSchedule] = useState<Schedule | null>(null);

  // State for Modal
  const [selectedDrill, setSelectedDrill] = useState<string | null>(null);
  const [players, setPlayers] = useState(18);
  const [age, setAge] = useState('U-14');
  const [loadingDrill, setLoadingDrill] = useState(false);
  const [explanation, setExplanation] = useState<string | null>(null);

  const generateSchedule = async () => {
    setLoadingSchedule(true);
    try {
      const res = await fetch('/api/generate_schedule', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: teamName,
          weakness,
          durationWeeks: duration
        })
      });
      const data = await res.json();
      if (data.schedule) {
        setSchedule(data.schedule);
      } else {
        alert("Failed to generate schedule");
      }
    } catch (err) {
      console.error(err);
      alert("Error generating schedule");
    } finally {
      setLoadingSchedule(false);
    }
  };

  const getDrillExplanation = async () => {
    if (!selectedDrill) return;
    setLoadingDrill(true);
    setExplanation(null);
    try {
      const res = await fetch('/api/explain_drill', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          drillName: selectedDrill,
          players,
          age
        })
      });
      const data = await res.json();
      if (data.explanation) {
        setExplanation(data.explanation);
      } else {
        alert("Failed to get explanation");
      }
    } catch (err) {
      console.error(err);
      alert("Error getting explanation");
    } finally {
      setLoadingDrill(false);
    }
  };

  // Helper to close modal
  const closeModal = () => {
    setSelectedDrill(null);
    setExplanation(null);
  }

  return (
    <div className="container">
      <header className="header">
        <h1>ProPitch AI</h1>
        <p>Intelligent Football Season Planner</p>
      </header>

      {!schedule && (
        <section className="setup-card">
          <h2 style={{ marginBottom: '1.5rem' }}>Create Season Plan</h2>
          <div className="form-group">
            <label>Team Name</label>
            <input
              className="form-input"
              value={teamName}
              onChange={(e) => setTeamName(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>Team Weakness</label>
            <select
              className="form-input"
              value={weakness}
              onChange={(e) => setWeakness(e.target.value)}
            >
              <option>Defense</option>
              <option>Possession</option>
              <option>Finishing</option>
              <option>Fitness</option>
            </select>
          </div>
          <div className="form-group">
            <label>Schedule Duration (Weeks)</label>
            <input
              type="number"
              className="form-input"
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              min={1} max={12}
            />
          </div>
          <button
            className="btn btn-accent"
            style={{ width: '100%' }}
            onClick={generateSchedule}
            disabled={loadingSchedule}
          >
            {loadingSchedule ? 'Designing Schedule...' : 'Generate Plan'}
          </button>
        </section>
      )}

      {schedule && (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
            <h2>{teamName}'s {duration} Week Plan</h2>
            <button className="btn" onClick={() => setSchedule(null)}>New Plan</button>
          </div>

          <div className="calendar-grid">
            {Object.entries(schedule).map(([day, drills], index) => (
              <div key={index} className="day-card">
                <div className="day-header">{day}</div>
                <div className="drill-list">
                  {drills.map((drill, idx) => (
                    <div
                      key={idx}
                      className="drill-item"
                      onClick={() => setSelectedDrill(drill)}
                    >
                      <span>{drill}</span>
                      <span className="drill-tag">View</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {/* Drill Detail Modal */}
      {selectedDrill && (
        <div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) closeModal(); }}>
          <div className="modal">
            <div className="modal-header">
              <h2>{selectedDrill}</h2>
              <button className="close-btn" onClick={closeModal}>&times;</button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
              <div className="form-group">
                <label>Players Present</label>
                <input
                  type="number"
                  className="form-input"
                  value={players}
                  onChange={(e) => setPlayers(Number(e.target.value))}
                />
              </div>
              <div className="form-group">
                <label>Age Group</label>
                <select
                  className="form-input"
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                >
                  <option>U-10</option>
                  <option>U-12</option>
                  <option>U-14</option>
                  <option>U-16</option>
                  <option>Adult</option>
                </select>
              </div>
            </div>

            <button
              className="btn btn-accent"
              style={{ width: '100%' }}
              onClick={getDrillExplanation}
              disabled={loadingDrill}
            >
              {loadingDrill ? 'AI is thinking...' : 'Get Instructor Setup'}
            </button>

            {explanation && (
              <div className="ai-response">
                <h3>Drill Instructions</h3>
                <p>{explanation}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
