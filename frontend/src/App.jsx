import { useState } from 'react';
import axios from 'axios';

function App() {
  const [endpoints, setEndpoints] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [totalDiscovered, setTotalDiscovered] = useState(0);
  const [savedEndpoints, setSavedEndpoints] = useState([]);

  const scan = async (target) => {
    setLoading(true);
    setError(null);
    setEndpoints([]);
    
    try {
      const res = await axios.post('http://localhost:8000/scan', { target });
      setEndpoints(res.data.endpoints);
      setTotalDiscovered(res.data.total_discovered || res.data.endpoints.length);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadSavedEndpoints = async () => {
    try {
      const res = await axios.get('http://localhost:8000/endpoints');
      setSavedEndpoints(res.data.endpoints);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  return (
    <div>
      <h1>🔍 StateVault Prober</h1>
      <p>Crawl web applications and discover HTTP endpoints</p>
      
      <div>
        <button 
          onClick={() => scan('http://localhost:3000')} 
          disabled={loading}
        >
          {loading ? 'Scanning...' : 'Scan Juice Shop'}
        </button>
        
        <button onClick={loadSavedEndpoints}>
          View Saved Endpoints
        </button>
      </div>

      {error && <div className="error">Error: {error}</div>}
      
      {totalDiscovered > 0 && (
        <div className="success">
          ✓ Discovered {totalDiscovered} endpoints (showing first 10, saved first 50 to DB)
        </div>
      )}

      {endpoints.length > 0 && (
        <div>
          <h2>Latest Scan Results</h2>
          <ul>
            {endpoints.map((e, i) => (
              <li key={i}>
                <span className="endpoint-method">{e.method}</span>
                <span className="endpoint-url">{e.url}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {savedEndpoints.length > 0 && (
        <div>
          <h2>Saved Endpoints (Last 100)</h2>
          <ul>
            {savedEndpoints.map((ep) => (
              <li key={ep.id}>
                <span className="endpoint-method">{ep.method}</span>
                <span className="endpoint-url">{ep.url}</span>
                <div style={{fontSize: '12px', color: '#666', marginTop: '5px'}}>
                  Target: {ep.target_domain} | Discovered: {new Date(ep.discovered_at).toLocaleString()}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default App;
