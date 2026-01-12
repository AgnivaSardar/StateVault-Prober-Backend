# StateVault Prober - Research Implementation Roadmap

## Current Status (Phase 1 Complete ✓)

### ✅ Implemented Foundation
- **FastAPI Backend**: REST API with async support
- **Playwright Crawler**: Headless browser crawling with request capture
- **PostgreSQL Integration**: Endpoint storage (optional)
- **React Frontend**: Basic scan UI with endpoint display
- **Docker Setup**: Juice Shop + PostgreSQL containers
- **Windows Compatibility**: Thread pool executor for Playwright

### 📊 What We Have vs Research Requirements

| Component | Status | Priority | Notes |
|-----------|--------|----------|-------|
| Dynamic Crawler | ✓ Basic | HIGH | Need enhanced state capture |
| Graph Construction (NetworkX) | ✗ Missing | **CRITICAL** | Core research contribution |
| Feature Extraction | ✗ Missing | **CRITICAL** | Graph + URL features |
| Attack Technique Library | ✗ Missing | HIGH | GitHub scripts integration |
| Online ML (River) | ✗ Missing | **CRITICAL** | Continual learning core |
| Neural Models (PyTorch) | ✗ Missing | MEDIUM | Alternative classifier |
| Safety Scoring | ✗ Missing | HIGH | 0-100 production score |
| Human-in-Loop Feedback | ✗ Missing | HIGH | Label correction UI |
| Graph Visualization | ✗ Missing | MEDIUM | Cytoscape.js integration |
| Technique Executor | ✗ Missing | HIGH | IDOR/BOLA/SQL tests |
| Model Persistence | ✗ Missing | **CRITICAL** | Cross-app learning |
| Metrics Dashboard | ✗ Missing | MEDIUM | Accuracy evolution |

---

## Phase 2: Graph-Based State Modeling (Week 1-2)

### Objective
Implement NetworkX graph construction from crawled endpoints to model application state flows.

### Tasks

#### 2.1 Enhanced Crawler with State Capture
**File**: `backend/crawler/enhanced_crawler.py`

```python
# Capture DOM interactions, form submissions, button clicks
# Track authentication state changes
# Record request/response chains (page → API → page)
# Build navigation tree structure
```

**Key Features**:
- Track user flows: login → dashboard → API calls
- Capture state transitions (authenticated vs anonymous)
- Record CRUD operation sequences
- Detect React/SPA state changes

#### 2.2 Graph Construction Engine
**File**: `backend/graph/state_graph.py`

```python
import networkx as nx

class ApplicationStateGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
    
    def add_page_node(self, url, properties)
    def add_api_node(self, endpoint, method, params)
    def add_edge(self, source, target, trigger_type)
    def extract_features(self) -> dict
    def detect_crud_chains(self) -> list
    def find_admin_flows(self) -> list
    def calculate_centrality_metrics(self) -> dict
```

**Graph Features to Extract**:
- Node degree (in/out)
- Path length from login/home
- Reachability from admin pages
- CRUD chain detection (Create→Read→Update→Delete)
- Betweenness centrality
- Clustering coefficient
- Cycle detection (potential infinite loops)

#### 2.3 Database Schema Updates
**File**: `backend/models/graph_models.py`

```sql
-- Store graphs as JSON + features as columns
CREATE TABLE application_graphs (
    id SERIAL PRIMARY KEY,
    scan_id INTEGER REFERENCES scans(id),
    graph_json JSONB,
    node_count INTEGER,
    edge_count INTEGER,
    max_depth INTEGER,
    admin_node_ratio FLOAT,
    created_at TIMESTAMP
);

CREATE TABLE graph_features (
    id SERIAL PRIMARY KEY,
    endpoint_id INTEGER REFERENCES endpoints(id),
    graph_id INTEGER REFERENCES application_graphs(id),
    degree_centrality FLOAT,
    betweenness_centrality FLOAT,
    distance_from_login INTEGER,
    in_crud_chain BOOLEAN,
    is_admin_flow BOOLEAN,
    created_at TIMESTAMP
);
```

---

## Phase 3: Attack Technique Library (Week 3-4)

### Objective
Integrate GitHub attack scripts and create structured technique execution framework.

### 3.1 Technique Library Structure
**Directory**: `backend/techniques/`

```
techniques/
├── __init__.py
├── base.py              # Base Technique class
├── idor/
│   ├── sequential_id.py
│   ├── uuid_enumeration.py
│   └── object_reference.py
├── bola/
│   ├── missing_auth.py
│   ├── broken_function_auth.py
│   └── excessive_data_exposure.py
├── injection/
│   ├── sql_injection.py
│   ├── nosql_injection.py
│   └── command_injection.py
├── logic/
│   ├── business_logic.py
│   ├── race_condition.py
│   └── parameter_pollution.py
└── registry.py          # Technique registry
```

**Base Technique Class**:
```python
class BaseTechnique:
    name: str
    category: str
    severity: str
    
    def is_applicable(self, endpoint: Endpoint, graph_features: dict) -> bool
    def execute(self, endpoint: Endpoint) -> TechniqueResult
    def parse_response(self, response) -> dict
```

### 3.2 Technique Sources Integration
- **PayloadsAllTheThings**: SQL/XSS/XXE payloads
- **PortSwigger Academy**: Lab-based attack patterns
- **Custom IDOR**: ID parameter enumeration
- **Custom BOLA**: Authorization bypass patterns

### 3.3 Execution Engine
**File**: `backend/engine/attack_engine.py`

```python
class AttackEngine:
    def __init__(self, technique_registry, rate_limiter):
        self.registry = technique_registry
        self.rate_limiter = rate_limiter
    
    async def execute_scan(self, scan_id: int):
        endpoints = get_endpoints(scan_id)
        graph_features = get_graph_features(scan_id)
        
        for endpoint in endpoints:
            applicable_techniques = self.select_techniques(
                endpoint, graph_features
            )
            
            for technique in applicable_techniques:
                result = await self.execute_with_retry(
                    technique, endpoint
                )
                self.store_result(result)
```

---

## Phase 4: Continual Learning ML Core (Week 5-6)

### Objective
Implement River-based online learning for vulnerability classification.

### 4.1 Feature Engineering Pipeline
**File**: `backend/ml/feature_extractor.py`

```python
class FeatureExtractor:
    def extract_url_features(self, endpoint):
        # Path tokens, depth, parameters, patterns
        pass
    
    def extract_graph_features(self, endpoint, graph):
        # Centrality, CRUD chain, admin flow
        pass
    
    def extract_response_features(self, response):
        # Status codes, error signatures, timing
        pass
    
    def extract_combined(self, endpoint, graph, response) -> np.array
```

**Feature Vector** (50-100 dimensions):
```python
features = {
    # URL Features (20)
    'path_depth': int,
    'has_id_param': bool,
    'has_uuid_param': bool,
    'method_is_get': bool,
    'method_is_post': bool,
    # ... parameter count, auth token presence
    
    # Graph Features (15)
    'degree_centrality': float,
    'betweenness_centrality': float,
    'distance_from_login': int,
    'in_crud_chain': bool,
    'reachable_from_admin': bool,
    # ... path length, clustering coefficient
    
    # Response Features (15)
    'status_code': int,
    'has_stack_trace': bool,
    'has_sql_error': bool,
    'response_time_ms': float,
    'content_length': int,
    # ... CORS headers, auth headers
}
```

### 4.2 Online Learning Model
**File**: `backend/ml/online_model.py`

```python
from river import tree, metrics, preprocessing

class VulnerabilityClassifier:
    def __init__(self):
        self.model = tree.HoeffdingTreeClassifier(
            grace_period=200,
            split_confidence=1e-5,
            tie_threshold=0.05,
            leaf_prediction='nba'
        )
        self.scaler = preprocessing.StandardScaler()
        self.metrics = {
            'accuracy': metrics.Accuracy(),
            'precision': metrics.Precision(),
            'recall': metrics.Recall(),
            'f1': metrics.F1()
        }
    
    def predict_proba(self, features: dict) -> dict:
        # Returns {'vulnerable': 0.85, 'safe': 0.15}
        pass
    
    def learn_one(self, features: dict, label: bool):
        # Update model with new labeled example
        pass
    
    def save(self, path: str):
        # Persist model to disk/DB
        pass
    
    def load(self, path: str):
        # Load previous model state
        pass
```

### 4.3 Model Persistence
**File**: `backend/models/ml_models.py`

```sql
CREATE TABLE ml_models (
    id SERIAL PRIMARY KEY,
    model_version INTEGER,
    model_binary BYTEA,  -- Pickled River model
    scaler_binary BYTEA,
    training_samples INTEGER,
    accuracy FLOAT,
    precision FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    created_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    endpoint_id INTEGER REFERENCES endpoints(id),
    model_id INTEGER REFERENCES ml_models(id),
    vulnerability_probability FLOAT,
    predicted_class VARCHAR(50),
    feature_vector JSONB,
    created_at TIMESTAMP
);
```

---

## Phase 5: Technique Selection AI (Week 7)

### Objective
Use ML to prioritize which techniques to run on which endpoints.

### 5.1 Technique Selection Model
**File**: `backend/ml/technique_selector.py`

```python
from river import multiclass

class TechniqueSelector:
    def __init__(self):
        # Multi-class classifier: predict best technique
        self.model = multiclass.OneVsRestClassifier(
            tree.HoeffdingTreeClassifier()
        )
    
    def predict_best_techniques(
        self, 
        endpoint_features: dict,
        top_k: int = 5
    ) -> List[str]:
        # Returns ['idor_sequential', 'bola_auth', ...]
        pass
    
    def learn_from_result(
        self,
        endpoint_features: dict,
        technique: str,
        found_vulnerability: bool
    ):
        # Update model when technique succeeds/fails
        pass
```

**Learning Loop**:
1. Model predicts top 5 techniques for endpoint
2. Execute techniques in predicted order
3. If vulnerability found, reward that technique
4. If no vulnerability, penalize predicted techniques
5. Model improves technique selection over time

---

## Phase 6: Safety Scoring System (Week 8)

### Objective
Compute 0-100 safety score for production applications.

### 6.1 Scoring Algorithm
**File**: `backend/scoring/safety_scorer.py`

```python
class SafetyScorer:
    def __init__(self):
        self.weights = {
            'vulnerability_density': 0.30,      # High/Medium/Low vuln counts
            'graph_complexity_risk': 0.15,      # Deep flows, many admin paths
            'technique_coverage': 0.15,         # % of applicable techniques run
            'ml_confidence': 0.20,              # Avg vulnerability probability
            'critical_flow_risk': 0.20          # Admin/auth/payment flows
        }
    
    def compute_safety_score(self, scan_id: int) -> dict:
        vuln_score = self.score_vulnerabilities(scan_id)
        graph_score = self.score_graph_risk(scan_id)
        coverage_score = self.score_technique_coverage(scan_id)
        ml_score = self.score_ml_confidence(scan_id)
        flow_score = self.score_critical_flows(scan_id)
        
        total = sum([
            vuln_score * self.weights['vulnerability_density'],
            graph_score * self.weights['graph_complexity_risk'],
            coverage_score * self.weights['technique_coverage'],
            ml_score * self.weights['ml_confidence'],
            flow_score * self.weights['critical_flow_risk']
        ])
        
        return {
            'safety_score': max(0, min(100, total)),
            'grade': self.score_to_grade(total),
            'breakdown': {...}
        }
```

**Score Calibration**:
- 90-100: Production ready (minimal risk)
- 75-89: Acceptable with monitoring
- 50-74: Needs remediation
- 25-49: High risk (multiple critical issues)
- 0-24: Unsafe (severe vulnerabilities)

---

## Phase 7: Human-in-the-Loop Feedback (Week 9)

### Objective
Allow users to correct false positives/negatives and retrain model.

### 7.1 Feedback Collection
**Frontend Component**: `frontend/src/components/FindingReview.jsx`

```jsx
function FindingReview({ finding }) {
  const [feedback, setFeedback] = useState(null);
  
  const submitFeedback = async (isRealVuln, severity) => {
    await axios.post('/api/feedback', {
      finding_id: finding.id,
      is_real_vulnerability: isRealVuln,
      corrected_severity: severity,
      user_notes: notes
    });
  };
  
  return (
    <div>
      <h3>{finding.technique_name}</h3>
      <p>{finding.description}</p>
      
      <button onClick={() => submitFeedback(true, 'high')}>
        ✓ Real Bug (High)
      </button>
      <button onClick={() => submitFeedback(false, null)}>
        ✗ False Positive
      </button>
    </div>
  );
}
```

### 7.2 Feedback Learning Loop
**File**: `backend/feedback/learning_loop.py`

```python
class FeedbackLearner:
    def __init__(self, vuln_model: VulnerabilityClassifier):
        self.model = vuln_model
    
    async def process_feedback(self, feedback_id: int):
        feedback = get_feedback(feedback_id)
        endpoint = get_endpoint(feedback.endpoint_id)
        features = extract_features(endpoint)
        
        # User says "real vulnerability"
        if feedback.is_real_vulnerability:
            label = 1
        else:
            label = 0
        
        # Update model with corrected label
        self.model.learn_one(features, label)
        
        # Update metrics
        self.update_metrics(feedback)
        
        # Save model state
        self.model.save()
```

### 7.3 Database Schema
```sql
CREATE TABLE user_feedback (
    id SERIAL PRIMARY KEY,
    finding_id INTEGER REFERENCES findings(id),
    user_id INTEGER,
    is_real_vulnerability BOOLEAN,
    corrected_severity VARCHAR(20),
    user_notes TEXT,
    created_at TIMESTAMP
);

CREATE TABLE model_retraining_log (
    id SERIAL PRIMARY KEY,
    model_id INTEGER REFERENCES ml_models(id),
    feedback_count INTEGER,
    accuracy_before FLOAT,
    accuracy_after FLOAT,
    retrained_at TIMESTAMP
);
```

---

## Phase 8: Enhanced Dashboard (Week 10-11)

### Objective
Build production-grade UI with graph visualization and metrics tracking.

### 8.1 Graph Visualization
**Component**: `frontend/src/components/StateGraphView.jsx`

```jsx
import Cytoscape from 'cytoscape';
import CytoscapeComponent from 'react-cytoscapejs';

function StateGraphView({ scanId }) {
  const [graph, setGraph] = useState(null);
  
  useEffect(() => {
    fetchGraph(scanId).then(data => {
      setGraph({
        nodes: data.nodes.map(n => ({
          data: { id: n.id, label: n.url, type: n.type }
        })),
        edges: data.edges.map(e => ({
          data: { source: e.from, target: e.to, label: e.trigger }
        }))
      });
    });
  }, [scanId]);
  
  return (
    <CytoscapeComponent
      elements={graph}
      style={{ width: '100%', height: '600px' }}
      layout={{ name: 'dagre' }}
    />
  );
}
```

### 8.2 Metrics Dashboard
**Component**: `frontend/src/components/MetricsDashboard.jsx`

```jsx
import { LineChart, BarChart, PieChart } from 'recharts';

function MetricsDashboard() {
  return (
    <div>
      {/* Accuracy Evolution Over Scans */}
      <LineChart data={accuracyHistory} />
      
      {/* Vulnerability Distribution */}
      <PieChart data={vulnBreakdown} />
      
      {/* Technique Success Rate */}
      <BarChart data={techniqueStats} />
      
      {/* Model Performance Table */}
      <Table data={modelMetrics} />
    </div>
  );
}
```

### 8.3 Live Scan Progress
**Component**: `frontend/src/components/ScanProgress.jsx`

```jsx
function ScanProgress({ scanId }) {
  const [progress, setProgress] = useState(null);
  
  useEffect(() => {
    // WebSocket connection for real-time updates
    const ws = new WebSocket(`ws://localhost:8000/ws/scan/${scanId}`);
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setProgress(data);
    };
  }, [scanId]);
  
  return (
    <div>
      <ProgressBar value={progress.percent} />
      <p>Crawled: {progress.endpoints_found}</p>
      <p>Techniques Run: {progress.techniques_executed}</p>
      <p>Vulnerabilities: {progress.vulnerabilities_found}</p>
    </div>
  );
}
```

---

## Phase 9: Evaluation & Validation (Week 12-13)

### 9.1 Benchmark Suite
**File**: `evaluation/benchmark.py`

```python
class BenchmarkRunner:
    def __init__(self):
        self.targets = [
            {'name': 'Juice Shop', 'url': 'http://localhost:3000'},
            {'name': 'DVWA', 'url': 'http://localhost:4000'},
            {'name': 'WebGoat', 'url': 'http://localhost:8080'},
        ]
    
    def run_full_benchmark(self):
        results = {}
        
        for target in self.targets:
            # Fresh model
            fresh_model = VulnerabilityClassifier()
            fresh_results = self.scan_with_model(target, fresh_model)
            
            # Continual model (pre-trained)
            continual_model = load_latest_model()
            continual_results = self.scan_with_model(target, continual_model)
            
            results[target['name']] = {
                'fresh': fresh_results,
                'continual': continual_results,
                'improvement': self.calculate_improvement(
                    fresh_results, continual_results
                )
            }
        
        return results
```

### 9.2 Cross-App Transfer Test
```python
def test_cross_app_transfer():
    # Train on Juice Shop, test on DVWA
    model = train_on_juiceshop()
    dvwa_accuracy = test_on_dvwa(model)
    
    # Compare to fresh model on DVWA
    fresh_model = VulnerabilityClassifier()
    fresh_accuracy = test_on_dvwa(fresh_model)
    
    assert dvwa_accuracy > fresh_accuracy, "Transfer learning failed"
```

### 9.3 Metrics Collection
**File**: `evaluation/metrics.py`

```python
class MetricsCollector:
    def collect_scan_metrics(self, scan_id: int) -> dict:
        return {
            'accuracy': calculate_accuracy(scan_id),
            'precision': calculate_precision(scan_id),
            'recall': calculate_recall(scan_id),
            'f1_score': calculate_f1(scan_id),
            'false_positive_rate': calculate_fpr(scan_id),
            'execution_time_seconds': get_scan_duration(scan_id),
            'endpoints_scanned': count_endpoints(scan_id),
            'techniques_executed': count_techniques(scan_id),
            'vulnerabilities_found': count_vulnerabilities(scan_id)
        }
```

---

## Phase 10: Production Deployment (Week 14)

### 10.1 Docker Compose Enhancement
**File**: `docker-compose.prod.yml`

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/statevault
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    volumes:
      - ./models:/app/models  # Persist ML models
  
  celery_worker:
    build: ./backend
    command: celery -A app.celery worker -l info
    depends_on:
      - redis
      - postgres
  
  frontend:
    build: ./frontend
    ports:
      - "80:80"
  
  postgres:
    image: postgres:15-alpine
    volumes:
      - pgdata:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
  
  juiceshop:
    image: bkimminich/juice-shop
  
  dvwa:
    image: vulnerables/web-dvwa

volumes:
  pgdata:
```

---

## Research Questions Mapping

| Research Question | Implementation Component | Validation Method |
|-------------------|-------------------------|-------------------|
| Cross-app model improvement | Phase 4: Online learning + model persistence | Benchmark: accuracy on scan 1 vs scan 10 |
| ML + techniques > techniques alone | Phase 5: Technique selector | A/B test: random selection vs ML-guided |
| Human feedback effectiveness | Phase 7: Feedback learning loop | Track accuracy before/after feedback |
| Safety score meaningfulness | Phase 6: Safety scoring | Correlation with known vuln counts |
| Neural vs tree models | Phase 4: Optional PyTorch MLP | Compare F1 scores on test set |
| GitHub techniques + prioritization | Phase 3 + 5: Library + selector | Execution time + detection rate |

---

## Next Steps to Continue

1. **Immediate** (This Week):
   - Set up project structure for all phases
   - Implement Phase 2.1: Enhanced crawler state capture
   - Create NetworkX graph construction skeleton

2. **Short-term** (Next 2 Weeks):
   - Complete graph feature extraction
   - Integrate first 5 attack techniques (IDOR + BOLA)
   - Implement River online learning model

3. **Mid-term** (Month 1-2):
   - Build technique library (20+ techniques)
   - Implement feedback loop
   - Create graph visualization UI

4. **Long-term** (Month 3):
   - Run full benchmark suite
   - Collect evaluation metrics
   - Write research paper sections

Would you like me to start implementing any specific phase? I recommend starting with **Phase 2 (Graph Construction)** since it's the core research contribution.
