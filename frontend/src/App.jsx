import { useCallback, useMemo, useState } from 'react';
import UploadForm from './components/UploadForm.jsx';
import ResultSummary from './components/ResultSummary.jsx';
import PointCloudViewer from './components/PointCloudViewer.jsx';
import { classifyPointCloud } from './api/classify.js';
import './styles/app.css';

const STATUS = {
  IDLE: 'idle',
  LOADING: 'loading',
  DONE: 'done',
  ERROR: 'error',
};

const statusCopy = {
  [STATUS.IDLE]: 'Ready for new point cloud ingestion',
  [STATUS.LOADING]: 'Processing point cloud...',
  [STATUS.DONE]: 'Inference complete',
  [STATUS.ERROR]: 'Classification failed',
};

export default function App() {
  const [status, setStatus] = useState(STATUS.IDLE);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleUpload = useCallback(async (file) => {
    setError('');
    setStatus(STATUS.LOADING);
    try {
      const response = await classifyPointCloud(file);
      setResult(response);
      setStatus(STATUS.DONE);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Classification failed';
      setError(message);
      setStatus(STATUS.ERROR);
    }
  }, []);

  const infoMessage = useMemo(() => {
    if (status === STATUS.LOADING) return 'Processing point cloud...';
    if (status === STATUS.DONE && !result) return 'No data returned.';
    return '';
  }, [status, result]);

  return (
    <div className="liquid-bg">
      <div className="bg-glow bg-glow-one" />
      <div className="bg-glow bg-glow-two" />
      <div className="bg-glow bg-glow-three" />
      <div className="app-shell">
        <nav className="glass-card nav-bar">
          <div className="brand">
            <span className="tag">Aurora</span>
            <p>LiDAR Intelligence Console</p>
          </div>
          <div className="nav-actions">
            <a href="README.md" className="ghost-btn">
              Docs
            </a>
            <button
              type="button"
              className="primary-btn"
              onClick={() => window.open('https://opentopography.org/', '_blank')}
            >
              Explore Datasets
            </button>
          </div>
        </nav>

        <header className="glass-card hero">
          <div>
            <p className="section-label">Pipeline status</p>
            <h1>Next-Gen LiDAR Intelligence</h1>
            <p className="hero-copy">
              Upload LAS/LAZ/PLY point clouds, normalize them server-side, and run PointNet inference
              with full telemetry. Monitor dataset health, backend logs, and class statistics in real time.
            </p>
          </div>
          <div className="status-grid">
            <article className={`status-chip status-${status}`}>
              <span>{statusCopy[status]}</span>
            </article>
            <article className="status-chip">
              <span>Total Points</span>
              <strong>{result?.points.length ?? 0}</strong>
            </article>
            <article className="status-chip">
              <span>Distinct Classes</span>
              <strong>{result ? Object.keys(result.classStats).length : '—'}</strong>
            </article>
          </div>
        </header>

        <main className="main-grid">
          <section className="glass-card upload-panel">
            <div className="panel-header">
              <h2>Upload capsule</h2>
              <p>Drag & drop LAZ/LAS/PLY tiles or choose from your dataset locker.</p>
            </div>
            <UploadForm onUpload={handleUpload} isLoading={status === STATUS.LOADING} />
            {infoMessage && <p className="status-message">{infoMessage}</p>}
            {error && <p className="error-message">{error}</p>}
          </section>

          <section className="glass-card data-panel">
            <h2>Data readiness</h2>
            <ul>
              <li>Ensure USGS / Semantic3D tiles include point classification labels.</li>
              <li>Normalize files via preprocess script for consistent scaling.</li>
              <li>Store raw datasets under <code>data/raw/&lt;source&gt;</code> for reproducibility.</li>
            </ul>
          </section>

          <section className="glass-card summary-panel">
            <ResultSummary summary={result?.classStats ?? {}} totalPoints={result?.points.length ?? 0} />
          </section>

          <section className="glass-card viewer-panel">
            <PointCloudViewer points={result?.points ?? []} />
          </section>
        </main>

        <footer>
          <span>PointNet inference served by FastAPI backend • Viewer powered by Three.js</span>
        </footer>
      </div>
    </div>
  );
}
