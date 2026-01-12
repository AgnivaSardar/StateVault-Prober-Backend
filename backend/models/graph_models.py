"""
Database models for graph storage and analysis.
Extends the basic endpoint model with graph-derived features.
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://statevault:statevault_secret@localhost:5432/statevault_db")

try:
    engine = create_engine(DATABASE_URL, connect_args={"connect_timeout": 3})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
except Exception as e:
    print(f"Database engine error: {e}")
    engine = None
    SessionLocal = None
    Base = None


class Scan(Base):
    """Represents a scan of a target application"""
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    target_url = Column(String(500), index=True)
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    
    # Graph data
    graph_json = Column(JSON, nullable=True)  # Full graph structure
    nodes_count = Column(Integer, default=0)
    edges_count = Column(Integer, default=0)
    
    # Statistics
    pages_discovered = Column(Integer, default=0)
    endpoints_discovered = Column(Integer, default=0)
    crud_chains_found = Column(Integer, default=0)
    admin_flows_found = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)


class Endpoint(Base):
    """Represents a discovered API endpoint"""
    __tablename__ = "endpoints"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, index=True)
    url = Column(String(500), index=True)
    method = Column(String(10))
    
    # URL features
    path = Column(String(500))
    path_depth = Column(Integer)
    
    # Parameters
    params = Column(JSON)
    has_id_param = Column(Boolean)
    has_uuid_param = Column(Boolean)
    param_count = Column(Integer)
    
    # Response
    status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Float, nullable=True)
    
    # Context
    parent_page = Column(String(500), nullable=True)
    auth_state = Column(String(50), default="anonymous")  # anonymous, authenticated, admin
    triggered_by = Column(String(100), nullable=True)
    request_chain = Column(JSON, nullable=True)  # Sequence of URLs
    
    created_at = Column(DateTime, default=datetime.utcnow)


class GraphFeatures(Base):
    """Stores graph-derived features for each endpoint"""
    __tablename__ = "graph_features"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, index=True)
    endpoint_id = Column(Integer, index=True)
    
    # URL features
    path_depth = Column(Integer)
    has_id_param = Column(Boolean)
    has_uuid_param = Column(Boolean)
    param_count = Column(Integer)
    method_get = Column(Boolean)
    method_post = Column(Boolean)
    method_put = Column(Boolean)
    method_delete = Column(Boolean)
    
    # Graph structure features
    degree_centrality = Column(Float)
    betweenness_centrality = Column(Float)
    in_degree = Column(Integer)
    out_degree = Column(Integer)
    
    # Distance features
    distance_from_login = Column(Integer)
    distance_from_home = Column(Integer)
    distance_from_admin = Column(Integer)
    
    # Flow features
    reachable_from_admin = Column(Boolean)
    reachable_from_login = Column(Boolean)
    in_crud_chain = Column(Boolean)
    
    # Auth features
    requires_auth = Column(Boolean)
    is_admin_endpoint = Column(Boolean)
    
    # Response features
    status_code = Column(Integer)
    is_error_response = Column(Boolean)
    
    # Full feature vector for ML
    feature_vector = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class ApplicationGraph(Base):
    """Stores application state graph metadata"""
    __tablename__ = "application_graphs"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, index=True)
    
    # Graph statistics
    total_nodes = Column(Integer)
    total_edges = Column(Integer)
    endpoint_count = Column(Integer)
    page_count = Column(Integer)
    admin_node_ratio = Column(Float)
    avg_degree = Column(Float)
    max_depth = Column(Integer)
    has_cycles = Column(Boolean)
    strongly_connected_components = Column(Integer)
    weakly_connected_components = Column(Integer)
    
    # Graph structure (JSONB for querying)
    graph_data = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class CRUDChain(Base):
    """Represents detected CRUD operation chains"""
    __tablename__ = "crud_chains"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, index=True)
    
    # Chain data
    chain_endpoints = Column(JSON)  # List of endpoint IDs
    base_path = Column(String(500))
    
    # Operations found
    has_create = Column(Boolean)
    has_read = Column(Boolean)
    has_update = Column(Boolean)
    has_delete = Column(Boolean)
    
    # Risk assessment
    missing_operations = Column(Integer)  # Number of missing CRUD operations
    
    created_at = Column(DateTime, default=datetime.utcnow)


class AdminFlow(Base):
    """Represents detected admin-only flows"""
    __tablename__ = "admin_flows"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, index=True)
    
    # Flow data
    flow_path = Column(JSON)  # List of node IDs representing the path
    path_length = Column(Integer)
    
    # Analysis
    requires_authentication = Column(Boolean)
    admin_pages_count = Column(Integer)
    sensitive_endpoints = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)


# Create all tables
if engine and Base:
    Base.metadata.create_all(bind=engine)
    print("[OK] Database tables created")
