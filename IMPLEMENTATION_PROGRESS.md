# StateVault Prober - Implementation Progress

**Project**: Continual Learning Web Vulnerability Discovery Software  
**Student**: Agniva Sardar (24BPS1125)  
**Status**: Phase 2 (Graph Construction) - IN PROGRESS

---

## ✅ Phase 1: Foundation (COMPLETE)

### Implemented Components
- **FastAPI Backend**: REST API with async support, CORS configured
- **Basic Playwright Crawler**: Headless browser with request capture
- **PostgreSQL Integration**: Database models for endpoint storage
- **React Frontend**: Basic scan UI with endpoint list
- **Docker Setup**: docker-compose.yml for Juice Shop + PostgreSQL
- **Windows Compatibility**: Thread pool executor for Playwright subprocess issues

### Files Created
```
backend/
├── main.py                  # FastAPI app with /scan endpoint
├── requirements.txt          # Python dependencies
├── run_backend.bat          # Start script
└── test_crawler.py          # Test suite

frontend/
├── src/App.jsx              # React scan button UI
├── package.json             # Node dependencies
└── vite.config.js           # Dev server config

docker-compose.yml           # Juice Shop + PostgreSQL
```

---

## 🚧 Phase 2: Graph-Based State Modeling (IN PROGRESS)

### Research Contribution
**Key Novelty**: Graph-based application state modeling that captures:
- Page-to-page navigation flows
- API endpoint trigger chains
- Authentication state transitions
- CRUD operation sequences

### Newly Implemented (Today)

#### 1. Enhanced Crawler (`backend/crawler/enhanced_crawler.py`)
**Purpose**: Captures application state during crawling, not just endpoints.

**Features**:
- ✅ **BFS/DFS crawling** with configurable depth and page limits
- ✅ **State capture**: DOM interactions, button clicks, form submissions
- ✅ **Authentication tracking**: Anonymous vs authenticated vs admin states
- ✅ **Request chain logging**: Tracks sequence of API calls (page → API → page)
- ✅ **Page metadata extraction**: Forms, buttons, links, page types
- ✅ **Two-phase crawling**: Anonymous crawl + authenticated crawl (if credentials provided)

**Key Classes**:
- `CrawledEndpoint`: Endpoint with context (triggered_by, parent_page, auth_state, request_chain)
- `PageNode`: Page with extracted elements (forms, buttons, links, auth requirements)
- `EnhancedCrawler`: Main crawler orchestrating state capture

**Output**:
```python
{
    'pages': [
        {
            'url': 'http://localhost:3000/login',
            'page_type': 'login',
            'forms': [...],
            'buttons': [...],
            'requires_auth': False
        },
        ...
    ],
    'endpoints': [
        {
            'url': 'http://localhost:3000/api/users/1',
            'method': 'GET',
            'parent_page': 'http://localhost:3000/dashboard',
            'auth_state': 'authenticated',
            'request_chain': ['/login', '/dashboard', '/api/users/1']
        },
        ...
    ]
}
```

#### 2. Application State Graph (`backend/graph/state_graph.py`)
**Purpose**: Build NetworkX directed graph from crawled data, extract graph-based features for ML.

**Features**:
- ✅ **Graph construction**: Pages and endpoints as nodes, navigations and API calls as edges
- ✅ **Feature extraction**: 25+ features per endpoint from graph structure
- ✅ **CRUD chain detection**: Identifies Create/Read/Update/Delete operation sequences
- ✅ **Admin flow analysis**: Finds paths through admin sections
- ✅ **Centrality metrics**: Degree centrality, betweenness centrality
- ✅ **Distance features**: Distance from login, home, admin nodes
- ✅ **Graph-level features**: Complexity metrics (cycles, components, depth)

**Key Methods**:
- `build_from_crawl()`: Constructs graph from crawler output
- `extract_features()`: Returns `GraphFeatures` with per-endpoint and graph-level features
- `detect_crud_chains()`: Finds CRUD operation patterns
- `find_admin_flows()`: Discovers authentication-gated flows
- `to_json()` / `from_json()`: Persist/load graphs for continual learning

**Feature Vector (per endpoint)**:
```python
{
    # URL features (8)
    'path_depth': 3,
    'has_id_param': 1,
    'has_uuid_param': 0,
    'param_count': 2,
    'method_get': 1,
    'method_post': 0,
    
    # Graph structure features (4)
    'degree_centrality': 0.15,
    'betweenness_centrality': 0.08,
    'in_degree': 2,
    'out_degree': 1,
    
    # Distance features (3)
    'distance_from_login': 3,
    'distance_from_home': 2,
    'distance_from_admin': 5,
    
    # Flow features (3)
    'reachable_from_admin': 1,
    'in_crud_chain': 1,
    'requires_auth': 1,
    
    # Response features (2)
    'status_code': 200,
    'is_error_response': 0
}
```

**Graph-Level Features**:
```python
{
    'total_nodes': 50,
    'total_edges': 75,
    'endpoint_count': 30,
    'page_count': 20,
    'admin_node_ratio': 0.12,
    'avg_degree': 3.0,
    'max_depth': 6,
    'has_cycles': 1,
    'strongly_connected_components': 5,
    'weakly_connected_components': 2
}
```

### Directory Structure (Updated)
```
backend/
├── crawler/
│   ├── __init__.py
│   └── enhanced_crawler.py       # ✅ NEW: State-aware crawler
├── graph/
│   ├── __init__.py
│   └── state_graph.py            # ✅ NEW: NetworkX graph construction
├── ml/                           # ⏳ NEXT: Online learning models
├── techniques/                   # ⏳ NEXT: Attack technique library
├── scoring/                      # ⏳ NEXT: Safety scoring system
├── feedback/                     # ⏳ NEXT: Human-in-the-loop
└── main.py                       # ⏳ TODO: Integrate graph into /scan endpoint
```

---

## 📊 Research Questions Progress

| Research Question | Status | Implementation |
|-------------------|--------|----------------|
| **Q1**: Cross-app model improvement | 🟡 Pending | Phase 4: Online learning + model persistence needed |
| **Q2**: ML + techniques > techniques alone | 🟡 Pending | Phase 3+5: Technique library + selector needed |
| **Q3**: Human feedback effectiveness | 🟡 Pending | Phase 7: Feedback loop needed |
| **Q4**: Safety score meaningfulness | 🟡 Pending | Phase 6: Scoring algorithm needed |
| **Q5**: Neural vs tree models | 🟡 Pending | Phase 4: River + PyTorch models needed |
| **Q6**: GitHub techniques + prioritization | 🟡 Pending | Phase 3+5: Library + selector needed |

**Foundation for Research** (✅ Complete):
- Graph-based state modeling enables **all research questions**
- 25+ graph-derived features provide novel signal for ML models
- Request chain tracking enables attack pattern recognition

---

## 🎯 Next Immediate Steps

### Step 1: Integrate Graph into Main Endpoint (30 min)
Update `backend/main.py` to use enhanced crawler + graph construction:

```python
@app.post("/scan")
async def scan(request: ScanRequest):
    # 1. Run enhanced crawler
    crawler = EnhancedCrawler(request.target, max_depth=3, max_pages=50)
    crawl_data = await loop.run_in_executor(executor, crawler.crawl)
    
    # 2. Build graph
    graph = ApplicationStateGraph()
    graph.build_from_crawl(crawl_data)
    
    # 3. Extract features
    features = graph.extract_features()
    
    # 4. Save graph to DB (JSONB)
    save_graph(scan_id, graph.to_json(), features.graph_features)
    
    # 5. Save endpoints with graph features
    for endpoint_id, endpoint_features in features.endpoint_features.items():
        save_endpoint_features(endpoint_id, endpoint_features)
    
    return {
        'endpoints': crawl_data['endpoints'][:10],
        'graph_stats': features.graph_features,
        'crud_chains': len(graph.detect_crud_chains()),
        'admin_flows': len(graph.find_admin_flows())
    }
```

### Step 2: Update Database Schema (15 min)
Add tables for graph storage and features:

```sql
CREATE TABLE scans (
    id SERIAL PRIMARY KEY,
    target_url VARCHAR(500),
    graph_json JSONB,
    node_count INTEGER,
    edge_count INTEGER,
    created_at TIMESTAMP
);

CREATE TABLE graph_features (
    id SERIAL PRIMARY KEY,
    endpoint_id INTEGER REFERENCES endpoints(id),
    scan_id INTEGER REFERENCES scans(id),
    path_depth INTEGER,
    degree_centrality FLOAT,
    distance_from_login INTEGER,
    in_crud_chain BOOLEAN,
    feature_vector JSONB,
    created_at TIMESTAMP
);
```

### Step 3: Test End-to-End (15 min)
```bash
# Start backend
cd backend
.\run_backend.bat

# Test graph construction
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"target":"http://localhost:3000"}'

# Should return graph stats + endpoints
```

### Step 4: Phase 3 - Attack Technique Library (Next Session)
Start implementing IDOR/BOLA techniques:
- Create `backend/techniques/base.py` with `BaseTechnique` class
- Implement 5 basic techniques (IDOR sequential, BOLA auth bypass, SQL injection)
- Create technique registry and executor

---

## 📈 Progress Summary

### Completed (40%)
- ✅ Basic crawling infrastructure
- ✅ Database persistence
- ✅ Frontend UI skeleton
- ✅ **Enhanced state-aware crawler**
- ✅ **NetworkX graph construction**
- ✅ **Graph feature extraction (25+ features)**

### In Progress (20%)
- 🚧 Integration with main API endpoint
- 🚧 Database schema for graphs

### Pending (40%)
- ⏳ Attack technique library (Phase 3)
- ⏳ Online learning models (Phase 4)
- ⏳ Technique selection AI (Phase 5)
- ⏳ Safety scoring (Phase 6)
- ⏳ Human feedback loop (Phase 7)
- ⏳ Enhanced dashboard (Phase 8)
- ⏳ Benchmark evaluation (Phase 9)

---

## 🔬 Research Contribution So Far

### Novel Components Implemented
1. **State-Aware Crawler**: Captures authentication flows and request chains
2. **Application State Graph**: NetworkX-based model of page/API relationships
3. **Graph Feature Extraction**: 25+ features derived from graph structure
4. **CRUD Chain Detection**: Automatic discovery of Create/Read/Update/Delete patterns
5. **Admin Flow Analysis**: Identifies authentication-gated endpoints

### Comparison to Existing Tools
| Feature | Burp Suite | ZAP | StackHawk | **StateVault** |
|---------|------------|-----|-----------|----------------|
| Graph-based state modeling | ❌ | ❌ | ❌ | ✅ **NEW** |
| Request chain capture | ❌ | ❌ | ❌ | ✅ **NEW** |
| CRUD chain detection | ❌ | ❌ | ❌ | ✅ **NEW** |
| Graph-derived features for ML | ❌ | ❌ | ❌ | ✅ **NEW** |
| Cross-app continual learning | ❌ | ❌ | ❌ | ⏳ Coming |

---

## 📚 Documentation Files

- `RESEARCH_ROADMAP.md`: Full 14-week implementation plan
- `SETUP.md`: Complete setup instructions
- `DEPLOYMENT_STATUS.md`: Current deployment status
- `COMMANDS.md`: Quick command reference
- `README.md`: Project overview

---

## ⏭️ Recommendation for Next Session

**Priority**: Integrate graph construction into main `/scan` endpoint and test end-to-end.

**Why**: This validates Phase 2 implementation before moving to Phase 3 (techniques). Once integrated, you can:
1. Scan Juice Shop and visualize the state graph
2. Verify graph features are extracted correctly
3. Confirm database persistence works
4. Demonstrate graph-based modeling (research contribution)

**Time Estimate**: 1-2 hours for integration + testing

**After Integration**: Move to Phase 3 (Attack Technique Library) to start collecting vulnerability labels for ML training.

---

**Last Updated**: January 13, 2026  
**Implementation Status**: Phase 2 (Graph Construction) - 80% Complete
