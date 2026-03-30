import { useState, useEffect } from 'react'
import './index.css'

function App() {
  const [artStyle, setArtStyle] = useState('Vector Semantic City')
  const [language, setLanguage] = useState('Python')
  const [sourceCode, setSourceCode] = useState('import torch\nimport numpy as np\n\nclass NeuralArt(nn.Module):\n  def __init__(self):\n    super().__init__()\n    self.layers = []\n    # Generating abstract nodes...')
  
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [data, setData] = useState(null)
  const [liveAnalysis, setLiveAnalysis] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [expandedSections, setExpandedSections] = useState({})

  // Real-time analysis with debounce
  useEffect(() => {
    const timer = setTimeout(async () => {
      if (!sourceCode.trim()) return
      try {
        const response = await fetch('http://127.0.0.1:5001/api/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sourceCode, language, artStyle })
        })
        const resData = await response.json()
        if (response.ok) setLiveAnalysis(resData)
      } catch (err) {
        console.error("Live analysis failed", err)
      }
    }, 500)
    return () => clearTimeout(timer)
  }, [sourceCode, language, artStyle])


  const handleGenerate = async () => {
    if (!sourceCode.trim()) {
      setError("Please paste code first.")
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch('http://127.0.0.1:5001/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sourceCode, language, artStyle })
      })
      const responseData = await response.json()
      if (!response.ok) throw new Error(responseData.error || 'Generation failed')
      setData(responseData)
      setLiveAnalysis(responseData) // Sync live analysis on generate
      setShowModal(true)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    if (!data?.artwork_base64) return
    const link = document.createElement('a')
    link.href = data.artwork_base64
    link.download = `codeart-${artStyle.replace(/\s+/g, '-').toLowerCase()}.png`
    link.click()
  }

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }))
  }

  const getMetricLabel = (key) => {
    if (language === 'C') {
      if (key === 'classes') return 'Variables'
      if (key === 'methods') return 'Logic Control'
      if (key === 'imports') return 'Includes & Functions'
    }
    if (language === 'Java') {
      if (key === 'classes') return 'Methods'
      if (key === 'methods') return 'Loops & Conditionals'
      if (key === 'imports') return 'Classes'
    }
    return key.charAt(0).toUpperCase() + key.slice(1)
  }

  const renderNames = (names, sectionKey) => {
    if (!names || names.length === 0) return null
    const isExpanded = expandedSections[sectionKey]
    
    return (
      <div className={`metrics-names ${isExpanded ? 'expanded' : ''}`}>
        ({isExpanded ? names.join(', ') : names.slice(0, 5).join(', ') + (names.length > 5 ? '...' : '')})
        {names.length > 5 && (
          <span className="expand-hint"> {isExpanded ? '« show less' : '» show all'}</span>
        )}
      </div>
    )
  }

  return (
    <div className="dashboard-container">
      {/* Header */}
      <header className="header">
        <div className="header-stars">
          {[...Array(12)].map((_, i) => (
            <div key={i} className="star"></div>
          ))}
        </div>
        <div className="header-card">
          <div className="header-badge">
            <span className="badge-dot"></span>
            <span className="badge-text">AI-POWERED PLATFORM</span>
          </div>
          <h1 className="header-title">
            Code <span className="title-accent">Architect</span>
          </h1>
          <div className="header-pills">
            <span className="pill">Visual Builder</span>
            <span className="pill">AI-Powered</span>
            <span className="pill">Masterpieces</span>
          </div>
        </div>
      </header>


      <main className="main-content">
        {/* Source Structure */}
        <div className="section code-section">
          <div className="section-label">
            <span>Source Structure</span>
            <div className="lang-pill">
              <span>⚡</span>
              <select 
                className="lang-select"
                value={language} 
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option value="Python">Python</option>
                <option value="C">C</option>
                <option value="Java">Java</option>
              </select>
            </div>
          </div>
          <div className="code-container">
            <textarea
              className="code-textarea"
              value={sourceCode}
              onChange={(e) => setSourceCode(e.target.value)}
              spellCheck="false"
              placeholder="Paste your code here..."
            />
            {loading && (
              <div className="analyzing-overlay">
                <span className="dot-anim"></span>
                Analyzing Logic...
              </div>
            )}
          </div>
        </div>

        <div className="sidebar">
          {/* Metrics */}
          <div className="section metrics-section">
            <div className="section-label">Real-Time Analysis</div>
            <div className="metrics-grid">
              <div className="metric-item imports clickable" onClick={() => toggleSection('imports')}>
                <div className="metric-header">
                  <span className="metric-label">{getMetricLabel('imports')}:</span>
                  <span className="metric-value">{liveAnalysis?.metrics?.num_imports || 0}</span>
                </div>
                {renderNames(liveAnalysis?.details?.imports, 'imports')}
              </div>
              <div className="metric-item classes clickable" onClick={() => toggleSection('classes')}>
                <div className="metric-header">
                  <span className="metric-label">{getMetricLabel('classes')}:</span>
                  <span className="metric-value">{liveAnalysis?.metrics?.num_classes || 0}</span>
                </div>
                {renderNames(liveAnalysis?.details?.classes, 'classes')}
              </div>
              <div className="metric-item methods clickable" onClick={() => toggleSection('methods')}>
                <div className="metric-header">
                  <span className="metric-label">{getMetricLabel('methods')}:</span>
                  <span className="metric-value">{liveAnalysis?.metrics?.num_functions || 0}</span>
                </div>
                {renderNames(liveAnalysis?.details?.functions, 'methods')}
              </div>
              <div className="metric-item logic">
                <div className="metric-header">
                  <span className="metric-label">Logic & Control:</span>
                  <span className="metric-value">
                    {(liveAnalysis?.metrics?.num_loops || 0) + (liveAnalysis?.metrics?.num_conditionals || 0)}
                  </span>
                </div>
                <div className="metrics-names">
                  {liveAnalysis?.logic_labels ? 
                    `(${liveAnalysis.logic_labels.join(', ')})` : 
                    `(Loops: ${liveAnalysis?.metrics?.num_loops || 0}, Conditionals: ${liveAnalysis?.metrics?.num_conditionals || 0})`
                  }
                </div>
              </div>
              <div className="metric-item complexity">
                <div className="metric-header">
                  <span className="metric-label">Complexity:</span>
                  <span className="metric-value">{liveAnalysis?.metrics?.overall_complexity?.toFixed(1) || '0.0'}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Visual Style */}
          <div className="section options-section">
            <div className="section-label">Visual Style</div>
            <div className="style-select-container">
              <select
                className="style-select"
                value={artStyle}
                onChange={(e) => setArtStyle(e.target.value)}
              >
                <option value="Vector Semantic City">Vector Semantic City</option>
                <option value="The Code Ecosystem">The Code Ecosystem</option>
              </select>
            </div>
            
            <button className="generate-btn" onClick={handleGenerate} disabled={loading}>
              <span>✨</span> Generate Artwork
            </button>
          </div>
        </div>
      </main>


      {/* Modal for Results */}
      {showModal && data && (
        <div className="modal">
          <div className="modal-content">
            <div className="modal-body">
              <div className="modal-image-container">
                <img src={data.artwork_base64} alt="Generated Artwork" />
              </div>
              <div className="artwork-legend">
                <h3>Visual Map</h3>
                <div className="legend-content">
                  {data.metrics?.artwork_case === 1 && data.metrics?.visual_slots && (
                    Object.entries(data.metrics.visual_slots).map(([slotKey, slot]) => (
                      slot.count > 0 && (
                        <div className="legend-item" key={slotKey}>
                          <span className="legend-icon">{slot.icon}</span>
                          <div className="legend-text">
                            <strong>{slot.label}</strong>
                            <p>Mapped from {slot.type.charAt(0).toUpperCase() + slot.type.slice(1)} ({slot.count})</p>
                          </div>
                        </div>
                      )
                    ))
                  )}
                  
                  {data.metrics?.artwork_case === 3 && (
                    <>
                      <div className="legend-item">
                        <span className="legend-icon">⭕</span>
                        <div className="legend-text">
                          <strong>Circles</strong>
                          <p>Letters (a-z, A-Z) [{data.metrics?.case3_metrics?.letters || 0}]</p>
                        </div>
                      </div>
                      <div className="legend-item">
                        <span className="legend-icon">🔺</span>
                        <div className="legend-text">
                          <strong>Triangles</strong>
                          <p>Numbers (0-9) [{data.metrics?.case3_metrics?.numbers || 0}]</p>
                        </div>
                      </div>
                      <div className="legend-item">
                        <span className="legend-icon">⭐</span>
                        <div className="legend-text">
                          <strong>Stars</strong>
                          <p>Operators (+, -, *, /) [{data.metrics?.case3_metrics?.operators || 0}]</p>
                        </div>
                      </div>
                      <div className="legend-item">
                        <span className="legend-icon">🔲</span>
                        <div className="legend-text">
                          <strong>Squares</strong>
                          <p>Brackets [ {data.metrics?.case3_metrics?.brackets || 0} ]</p>
                        </div>
                      </div>
                    </>
                  )}
                </div>

                <div className="legend-footer">
                  <p>The layout and complexity reflect your code's architecture.</p>
                </div>
              </div>
            </div>
            <div className="modal-actions">
              <button className="modal-btn back" onClick={() => setShowModal(false)}>Close</button>
              <button className="modal-btn download" onClick={handleDownload}>Download</button>
            </div>
          </div>
        </div>
      )}

      {error && <div style={{ color: 'red', padding: '1rem', textAlign: 'center' }}>{error}</div>}
    </div>
  )
}

export default App
