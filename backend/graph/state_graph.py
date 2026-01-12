"""
Application State Graph Construction using NetworkX.
Builds directed graph of pages and API endpoints with flows.
"""
import networkx as nx
from typing import List, Dict, Tuple, Optional, Set
from urllib.parse import urlparse, parse_qs
import re
from dataclasses import dataclass
import json


@dataclass
class GraphFeatures:
    """Extracted features from application state graph"""
    # Node-level features (per endpoint)
    endpoint_features: Dict[str, Dict] = None
    
    # Graph-level features (whole application)
    graph_features: Dict = None


class ApplicationStateGraph:
    """
    Constructs and analyzes application state transition graph.
    
    Nodes: Pages and API endpoints
    Edges: Navigation actions, API calls, form submissions
    """
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.pages = []
        self.endpoints = []
        
    def build_from_crawl(self, crawl_data: Dict):
        """
        Build graph from crawler output.
        
        Args:
            crawl_data: Output from EnhancedCrawler.crawl()
        """
        self.pages = crawl_data['pages']
        self.endpoints = crawl_data['endpoints']
        
        # Add page nodes
        for page in self.pages:
            self._add_page_node(page)
        
        # Add API endpoint nodes
        for endpoint in self.endpoints:
            self._add_endpoint_node(endpoint)
        
        # Add edges (navigation, API triggers)
        self._add_navigation_edges()
        self._add_api_trigger_edges()
        self._add_form_submission_edges()
        
        print(f"Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges")
    
    def _add_page_node(self, page: Dict):
        """Add a page as a node in the graph"""
        node_id = self._get_page_id(page['url'])
        
        self.graph.add_node(
            node_id,
            type='page',
            url=page['url'],
            title=page['title'],
            page_type=page['page_type'],
            requires_auth=page['requires_auth'],
            is_admin=page['is_admin'],
            form_count=len(page['forms']),
            button_count=len(page['buttons']),
            link_count=len(page['links'])
        )
    
    def _add_endpoint_node(self, endpoint: Dict):
        """Add an API endpoint as a node in the graph"""
        node_id = self._get_endpoint_id(endpoint['url'], endpoint['method'])
        
        # Parse URL for features
        parsed = urlparse(endpoint['url'])
        path_tokens = [t for t in parsed.path.split('/') if t]
        
        # Detect ID parameters
        has_id_param = self._has_id_parameter(endpoint['url'], endpoint['params'])
        has_uuid_param = self._has_uuid_parameter(endpoint['url'], endpoint['params'])
        
        self.graph.add_node(
            node_id,
            type='endpoint',
            url=endpoint['url'],
            method=endpoint['method'],
            path=parsed.path,
            path_depth=len(path_tokens),
            has_id_param=has_id_param,
            has_uuid_param=has_uuid_param,
            param_count=len(endpoint['params']),
            status_code=endpoint.get('status_code'),
            auth_state=endpoint.get('auth_state', 'anonymous'),
            parent_page=endpoint.get('parent_page')
        )
    
    def _add_navigation_edges(self):
        """Add edges for page-to-page navigation"""
        for page in self.pages:
            source_id = self._get_page_id(page['url'])
            
            # Add edges to linked pages
            for link in page['links']:
                target_id = self._get_page_id(link)
                if self.graph.has_node(target_id):
                    self.graph.add_edge(
                        source_id,
                        target_id,
                        type='navigation',
                        trigger='link_click'
                    )
    
    def _add_api_trigger_edges(self):
        """Add edges from pages to API endpoints they trigger"""
        for endpoint in self.endpoints:
            endpoint_id = self._get_endpoint_id(endpoint['url'], endpoint['method'])
            parent_page = endpoint.get('parent_page')
            
            if parent_page:
                page_id = self._get_page_id(parent_page)
                if self.graph.has_node(page_id):
                    self.graph.add_edge(
                        page_id,
                        endpoint_id,
                        type='api_call',
                        trigger='xhr_request',
                        method=endpoint['method']
                    )
    
    def _add_form_submission_edges(self):
        """Add edges for form submissions"""
        for page in self.pages:
            source_id = self._get_page_id(page['url'])
            
            for form in page['forms']:
                if form['action']:
                    # Form submits to another page or API
                    action_url = form['action']
                    method = form['method'].upper()
                    
                    # Determine if it's a page or API endpoint
                    if '/api/' in action_url:
                        target_id = self._get_endpoint_id(action_url, method)
                    else:
                        target_id = self._get_page_id(action_url)
                    
                    if self.graph.has_node(target_id):
                        self.graph.add_edge(
                            source_id,
                            target_id,
                            type='form_submission',
                            trigger='form_submit',
                            method=method
                        )
    
    def extract_features(self) -> GraphFeatures:
        """
        Extract graph-based features for ML model.
        
        Returns:
            GraphFeatures with per-endpoint and graph-level features
        """
        endpoint_features = {}
        
        # Calculate centrality metrics (expensive, so cache)
        degree_centrality = nx.degree_centrality(self.graph)
        betweenness_centrality = nx.betweenness_centrality(self.graph)
        
        # Find special nodes
        login_nodes = self._find_login_nodes()
        home_nodes = self._find_home_nodes()
        admin_nodes = self._find_admin_nodes()
        
        # Extract features for each endpoint node
        for node_id in self.graph.nodes():
            node_data = self.graph.nodes[node_id]
            
            if node_data['type'] == 'endpoint':
                features = self._extract_endpoint_features(
                    node_id,
                    node_data,
                    degree_centrality,
                    betweenness_centrality,
                    login_nodes,
                    home_nodes,
                    admin_nodes
                )
                endpoint_features[node_id] = features
        
        # Extract graph-level features
        graph_features = self._extract_graph_features(admin_nodes)
        
        return GraphFeatures(
            endpoint_features=endpoint_features,
            graph_features=graph_features
        )
    
    def _extract_endpoint_features(
        self,
        node_id: str,
        node_data: Dict,
        degree_centrality: Dict,
        betweenness_centrality: Dict,
        login_nodes: Set,
        home_nodes: Set,
        admin_nodes: Set
    ) -> Dict:
        """Extract features for a single endpoint"""
        
        features = {
            # URL features
            'path_depth': node_data['path_depth'],
            'has_id_param': int(node_data['has_id_param']),
            'has_uuid_param': int(node_data['has_uuid_param']),
            'param_count': node_data['param_count'],
            'method_get': int(node_data['method'] == 'GET'),
            'method_post': int(node_data['method'] == 'POST'),
            'method_put': int(node_data['method'] == 'PUT'),
            'method_delete': int(node_data['method'] == 'DELETE'),
            
            # Graph structure features
            'degree_centrality': degree_centrality.get(node_id, 0),
            'betweenness_centrality': betweenness_centrality.get(node_id, 0),
            'in_degree': self.graph.in_degree(node_id),
            'out_degree': self.graph.out_degree(node_id),
            
            # Distance features
            'distance_from_login': self._shortest_path_length(login_nodes, node_id),
            'distance_from_home': self._shortest_path_length(home_nodes, node_id),
            'distance_from_admin': self._shortest_path_length(admin_nodes, node_id),
            
            # Flow features
            'reachable_from_admin': int(self._is_reachable_from(admin_nodes, node_id)),
            'reachable_from_login': int(self._is_reachable_from(login_nodes, node_id)),
            'in_crud_chain': int(self._is_in_crud_chain(node_id)),
            
            # Auth features
            'requires_auth': int(node_data['auth_state'] != 'anonymous'),
            'is_admin_endpoint': int('admin' in node_data['url'].lower()),
            
            # Response features
            'status_code': node_data.get('status_code', 0) or 0,
            'is_error_response': int(node_data.get('status_code', 0) >= 400) if node_data.get('status_code') else 0
        }
        
        return features
    
    def _extract_graph_features(self, admin_nodes: Set) -> Dict:
        """Extract application-level graph features"""
        
        total_nodes = self.graph.number_of_nodes()
        endpoint_nodes = [n for n, d in self.graph.nodes(data=True) if d['type'] == 'endpoint']
        page_nodes = [n for n, d in self.graph.nodes(data=True) if d['type'] == 'page']
        
        return {
            'total_nodes': total_nodes,
            'total_edges': self.graph.number_of_edges(),
            'endpoint_count': len(endpoint_nodes),
            'page_count': len(page_nodes),
            'admin_node_ratio': len(admin_nodes) / total_nodes if total_nodes > 0 else 0,
            'avg_degree': sum(dict(self.graph.degree()).values()) / total_nodes if total_nodes > 0 else 0,
            'max_depth': self._calculate_max_depth(),
            'has_cycles': int(not nx.is_directed_acyclic_graph(self.graph)),
            'strongly_connected_components': nx.number_strongly_connected_components(self.graph),
            'weakly_connected_components': nx.number_weakly_connected_components(self.graph)
        }
    
    def detect_crud_chains(self) -> List[List[str]]:
        """
        Detect CRUD (Create, Read, Update, Delete) operation chains.
        
        Returns:
            List of CRUD chains (sequences of endpoints)
        """
        crud_chains = []
        
        # Find endpoints with ID parameters (likely CRUD targets)
        id_endpoints = [
            n for n, d in self.graph.nodes(data=True)
            if d.get('type') == 'endpoint' and (d.get('has_id_param') or d.get('has_uuid_param'))
        ]
        
        # For each ID endpoint, find related CRUD operations
        for endpoint_id in id_endpoints:
            node_data = self.graph.nodes[endpoint_id]
            base_path = self._get_base_path(node_data['path'])
            
            # Find all operations on same resource
            related_ops = []
            for n, d in self.graph.nodes(data=True):
                if d.get('type') == 'endpoint' and self._get_base_path(d['path']) == base_path:
                    related_ops.append((n, d['method']))
            
            # Check if we have CRUD operations
            methods = {method for _, method in related_ops}
            if len(methods & {'POST', 'GET', 'PUT', 'DELETE'}) >= 3:
                crud_chains.append([n for n, _ in related_ops])
        
        return crud_chains
    
    def find_admin_flows(self) -> List[List[str]]:
        """
        Find flows through admin sections.
        
        Returns:
            List of paths through admin pages/endpoints
        """
        admin_nodes = self._find_admin_nodes()
        flows = []
        
        # Find all paths from login to admin nodes
        login_nodes = self._find_login_nodes()
        
        for login_node in login_nodes:
            for admin_node in admin_nodes:
                try:
                    paths = list(nx.all_simple_paths(
                        self.graph,
                        source=login_node,
                        target=admin_node,
                        cutoff=5  # Max path length
                    ))
                    flows.extend(paths)
                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    continue
        
        return flows
    
    def _find_login_nodes(self) -> Set[str]:
        """Find login-related nodes"""
        return {
            n for n, d in self.graph.nodes(data=True)
            if 'login' in d.get('url', '').lower() or d.get('page_type') == 'login'
        }
    
    def _find_home_nodes(self) -> Set[str]:
        """Find home page nodes"""
        return {
            n for n, d in self.graph.nodes(data=True)
            if d.get('page_type') == 'home' or d.get('url', '').endswith('/')
        }
    
    def _find_admin_nodes(self) -> Set[str]:
        """Find admin-related nodes"""
        return {
            n for n, d in self.graph.nodes(data=True)
            if d.get('is_admin') or 'admin' in d.get('url', '').lower()
        }
    
    def _shortest_path_length(self, source_nodes: Set, target_node: str) -> int:
        """Calculate shortest path from any source to target"""
        min_length = float('inf')
        
        for source in source_nodes:
            try:
                length = nx.shortest_path_length(self.graph, source, target_node)
                min_length = min(min_length, length)
            except (nx.NetworkXNoPath, nx.NodeNotFound):
                continue
        
        return min_length if min_length != float('inf') else -1
    
    def _is_reachable_from(self, source_nodes: Set, target_node: str) -> bool:
        """Check if target is reachable from any source"""
        for source in source_nodes:
            try:
                if nx.has_path(self.graph, source, target_node):
                    return True
            except nx.NodeNotFound:
                continue
        return False
    
    def _is_in_crud_chain(self, node_id: str) -> bool:
        """Check if endpoint is part of a CRUD chain"""
        crud_chains = self.detect_crud_chains()
        return any(node_id in chain for chain in crud_chains)
    
    def _calculate_max_depth(self) -> int:
        """Calculate maximum depth from root nodes"""
        home_nodes = self._find_home_nodes()
        if not home_nodes:
            return 0
        
        max_depth = 0
        for home_node in home_nodes:
            try:
                lengths = nx.single_source_shortest_path_length(self.graph, home_node)
                max_depth = max(max_depth, max(lengths.values()) if lengths else 0)
            except nx.NodeNotFound:
                continue
        
        return max_depth
    
    def _get_base_path(self, path: str) -> str:
        """Get base path without ID segments"""
        # Remove UUID and numeric ID patterns
        path = re.sub(r'/[a-f0-9-]{36}', '/:uuid', path)  # UUID
        path = re.sub(r'/\d+', '/:id', path)  # Numeric ID
        return path
    
    def _has_id_parameter(self, url: str, params: Dict) -> bool:
        """Check if URL or params contain ID"""
        # Check URL path
        if re.search(r'/\d+(/|$)', url):
            return True
        # Check query params
        id_patterns = ['id', 'user_id', 'order_id', 'item_id']
        return any(key.lower() in id_patterns for key in params.keys())
    
    def _has_uuid_parameter(self, url: str, params: Dict) -> bool:
        """Check if URL or params contain UUID"""
        uuid_pattern = r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}'
        if re.search(uuid_pattern, url):
            return True
        return any(re.search(uuid_pattern, str(v)) for v in params.values())
    
    def _get_page_id(self, url: str) -> str:
        """Generate consistent node ID for page"""
        parsed = urlparse(url)
        return f"page:{parsed.netloc}{parsed.path}"
    
    def _get_endpoint_id(self, url: str, method: str) -> str:
        """Generate consistent node ID for endpoint"""
        parsed = urlparse(url)
        return f"endpoint:{method}:{parsed.netloc}{parsed.path}"
    
    def to_json(self) -> str:
        """Export graph as JSON"""
        data = nx.node_link_data(self.graph)
        return json.dumps(data, indent=2)
    
    def from_json(self, json_str: str):
        """Import graph from JSON"""
        data = json.loads(json_str)
        self.graph = nx.node_link_graph(data)
    
    def visualize_graph(self, output_file: str = "graph.html"):
        """Generate HTML visualization (for debugging)"""
        try:
            from pyvis.network import Network
            
            net = Network(height="750px", width="100%", directed=True)
            
            # Add nodes with colors based on type
            for node_id, node_data in self.graph.nodes(data=True):
                color = {
                    'page': '#4CAF50',
                    'endpoint': '#2196F3'
                }.get(node_data.get('type'), '#9E9E9E')
                
                title = f"{node_data.get('type')}: {node_data.get('url')}"
                net.add_node(node_id, label=node_id.split(':')[-1][:20], color=color, title=title)
            
            # Add edges
            for source, target, edge_data in self.graph.edges(data=True):
                net.add_edge(source, target, title=edge_data.get('type'))
            
            net.save_graph(output_file)
            print(f"Graph visualization saved to {output_file}")
            
        except ImportError:
            print("pyvis not installed. Run: pip install pyvis")


if __name__ == "__main__":
    # Test graph construction
    from enhanced_crawler import EnhancedCrawler
    
    print("Testing Graph Construction...")
    
    # Crawl a target
    crawler = EnhancedCrawler("http://localhost:3000", max_depth=2, max_pages=20)
    crawl_data = crawler.crawl()
    
    # Build graph
    graph = ApplicationStateGraph()
    graph.build_from_crawl(crawl_data)
    
    # Extract features
    features = graph.extract_features()
    
    print("\nGraph Features:")
    print(f"Total nodes: {features.graph_features['total_nodes']}")
    print(f"Total edges: {features.graph_features['total_edges']}")
    print(f"Endpoint count: {features.graph_features['endpoint_count']}")
    print(f"Admin node ratio: {features.graph_features['admin_node_ratio']:.2f}")
    
    print("\nSample Endpoint Features:")
    for endpoint_id, endpoint_features in list(features.endpoint_features.items())[:3]:
        print(f"\n{endpoint_id}:")
        for key, value in list(endpoint_features.items())[:5]:
            print(f"  {key}: {value}")
    
    # Detect CRUD chains
    crud_chains = graph.detect_crud_chains()
    print(f"\nCRUD chains detected: {len(crud_chains)}")
    
    # Find admin flows
    admin_flows = graph.find_admin_flows()
    print(f"Admin flows found: {len(admin_flows)}")
