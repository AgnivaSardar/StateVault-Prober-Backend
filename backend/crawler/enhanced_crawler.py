"""
Enhanced crawler with state capture for graph construction.
Captures DOM interactions, authentication flows, and request chains.
"""
from playwright.sync_api import sync_playwright, Page
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from urllib.parse import urlparse, urljoin
import json
import hashlib
from datetime import datetime


@dataclass
class CrawledEndpoint:
    """Represents a discovered endpoint with context"""
    url: str
    method: str
    headers: Dict[str, str]
    params: Dict[str, any]
    status_code: Optional[int] = None
    response_body: Optional[str] = None
    response_time_ms: Optional[float] = None
    triggered_by: Optional[str] = None  # What action triggered this request
    parent_page: Optional[str] = None   # Page where request originated
    auth_state: str = "anonymous"       # anonymous, authenticated, admin
    request_chain: List[str] = field(default_factory=list)  # Sequence of requests


@dataclass
class PageNode:
    """Represents a page in the application"""
    url: str
    title: str
    page_type: str  # home, login, dashboard, admin, api
    forms: List[Dict] = field(default_factory=list)
    buttons: List[Dict] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    requires_auth: bool = False
    is_admin: bool = False


class EnhancedCrawler:
    """
    Enhanced crawler that builds application state graph.
    Tracks user flows, authentication states, and request chains.
    """
    
    def __init__(self, target_url: str, max_depth: int = 5, max_pages: int = 100):
        self.target_url = target_url
        self.base_domain = urlparse(target_url).netloc
        self.max_depth = max_depth
        self.max_pages = max_pages
        
        # Crawl state
        self.visited_pages: Set[str] = set()
        self.visited_endpoints: Set[str] = set()
        self.pages: List[PageNode] = []
        self.endpoints: List[CrawledEndpoint] = []
        self.request_chain: List[str] = []
        
        # Authentication tracking
        self.auth_cookies: Dict = {}
        self.auth_tokens: Dict = {}
        self.current_auth_state = "anonymous"
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL for deduplication"""
        parsed = urlparse(url)
        # Remove query params for page URLs, keep for API endpoints
        if '/api/' in url or parsed.path.endswith('.json'):
            return url
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
    
    def _is_same_domain(self, url: str) -> bool:
        """Check if URL is within target domain"""
        return urlparse(url).netloc == self.base_domain
    
    def _detect_page_type(self, page: Page, url: str) -> str:
        """Detect page type based on URL and content"""
        url_lower = url.lower()
        
        if 'login' in url_lower or 'signin' in url_lower:
            return 'login'
        elif 'admin' in url_lower or 'dashboard' in url_lower:
            return 'admin'
        elif 'register' in url_lower or 'signup' in url_lower:
            return 'register'
        elif url == self.target_url or url == self.target_url + '/':
            return 'home'
        elif '/api/' in url_lower:
            return 'api'
        else:
            return 'page'
    
    def _extract_forms(self, page: Page) -> List[Dict]:
        """Extract all forms from page"""
        forms = []
        try:
            form_elements = page.query_selector_all('form')
            for form in form_elements:
                form_data = {
                    'action': form.get_attribute('action') or '',
                    'method': form.get_attribute('method') or 'get',
                    'inputs': []
                }
                
                # Extract input fields
                inputs = form.query_selector_all('input, textarea, select')
                for inp in inputs:
                    input_data = {
                        'type': inp.get_attribute('type') or 'text',
                        'name': inp.get_attribute('name') or '',
                        'id': inp.get_attribute('id') or '',
                        'required': inp.get_attribute('required') is not None
                    }
                    form_data['inputs'].append(input_data)
                
                forms.append(form_data)
        except Exception as e:
            print(f"Error extracting forms: {e}")
        
        return forms
    
    def _extract_buttons(self, page: Page) -> List[Dict]:
        """Extract clickable buttons and their potential actions"""
        buttons = []
        try:
            button_elements = page.query_selector_all('button, a[role="button"], input[type="submit"]')
            for btn in button_elements[:20]:  # Limit to first 20
                button_data = {
                    'text': btn.inner_text()[:50] if btn.inner_text() else '',
                    'type': btn.get_attribute('type') or 'button',
                    'onclick': btn.get_attribute('onclick') or '',
                    'href': btn.get_attribute('href') or ''
                }
                buttons.append(button_data)
        except Exception as e:
            print(f"Error extracting buttons: {e}")
        
        return buttons
    
    def _extract_links(self, page: Page) -> List[str]:
        """Extract all navigation links"""
        links = []
        try:
            link_elements = page.query_selector_all('a[href]')
            for link in link_elements[:50]:  # Limit to first 50
                href = link.get_attribute('href')
                if href:
                    full_url = urljoin(page.url, href)
                    if self._is_same_domain(full_url):
                        links.append(full_url)
        except Exception as e:
            print(f"Error extracting links: {e}")
        
        return links
    
    def _handle_request(self, request, parent_page: str):
        """Capture outgoing request"""
        url = request.url
        method = request.method
        
        # Skip static resources
        if any(url.endswith(ext) for ext in ['.css', '.js', '.png', '.jpg', '.gif', '.ico', '.woff', '.woff2']):
            return
        
        # Create endpoint fingerprint
        endpoint_key = f"{method}:{url}"
        if endpoint_key in self.visited_endpoints:
            return
        
        self.visited_endpoints.add(endpoint_key)
        
        # Extract parameters
        params = {}
        parsed = urlparse(url)
        if parsed.query:
            from urllib.parse import parse_qs
            params = {k: v[0] if len(v) == 1 else v for k, v in parse_qs(parsed.query).items()}
        
        endpoint = CrawledEndpoint(
            url=url,
            method=method,
            headers=dict(request.headers),
            params=params,
            triggered_by="navigation",
            parent_page=parent_page,
            auth_state=self.current_auth_state,
            request_chain=self.request_chain.copy()
        )
        
        self.endpoints.append(endpoint)
        self.request_chain.append(url)
    
    def _handle_response(self, response):
        """Capture response data"""
        url = response.url
        
        # Find matching endpoint
        for endpoint in self.endpoints:
            if endpoint.url == url and endpoint.status_code is None:
                endpoint.status_code = response.status
                try:
                    # Store small response bodies only
                    if response.status != 304 and 'json' in response.headers.get('content-type', ''):
                        body = response.text()
                        if len(body) < 10000:  # Limit to 10KB
                            endpoint.response_body = body
                except Exception:
                    pass
                break
    
    def crawl_page(self, page: Page, url: str, depth: int = 0) -> PageNode:
        """Crawl a single page and extract state"""
        if depth >= self.max_depth or len(self.visited_pages) >= self.max_pages:
            return None
        
        normalized_url = self._normalize_url(url)
        if normalized_url in self.visited_pages:
            return None
        
        self.visited_pages.add(normalized_url)
        
        try:
            # Navigate to page
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(2000)  # Wait for JS to settle
            
            # Extract page information
            page_node = PageNode(
                url=url,
                title=page.title() or '',
                page_type=self._detect_page_type(page, url),
                forms=self._extract_forms(page),
                buttons=self._extract_buttons(page),
                links=self._extract_links(page),
                requires_auth='login' in page.url.lower() or 'unauthorized' in page.content().lower(),
                is_admin='admin' in page.url.lower() or 'dashboard' in page.url.lower()
            )
            
            self.pages.append(page_node)
            
            # Click buttons to discover API endpoints
            self._explore_interactions(page, url, depth)
            
            return page_node
            
        except Exception as e:
            print(f"Error crawling {url}: {e}")
            return None
    
    def _explore_interactions(self, page: Page, url: str, depth: int):
        """Click buttons and explore interactive elements"""
        try:
            # Try clicking common buttons to discover API calls
            common_buttons = [
                'button:has-text("Search")',
                'button:has-text("Submit")',
                'button:has-text("Load")',
                'button[type="submit"]'
            ]
            
            for selector in common_buttons:
                try:
                    btn = page.query_selector(selector)
                    if btn and btn.is_visible():
                        # Set up request/response listeners before clicking
                        btn.click(timeout=2000)
                        page.wait_for_timeout(1000)
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error exploring interactions: {e}")
    
    def crawl(self, login_credentials: Optional[Dict] = None) -> Dict:
        """
        Main crawl method.
        Returns: {
            'pages': List[PageNode],
            'endpoints': List[CrawledEndpoint],
            'metadata': {...}
        }
        """
        print(f"Starting crawl of {self.target_url}")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()
            
            # Set up request/response listeners
            page.on("request", lambda req: self._handle_request(req, page.url))
            page.on("response", self._handle_response)
            
            # Phase 1: Anonymous crawl
            print("[Phase 1] Crawling as anonymous user...")
            self.current_auth_state = "anonymous"
            root_page = self.crawl_page(page, self.target_url, depth=0)
            
            # BFS through links
            to_visit = [(link, 1) for link in (root_page.links if root_page else [])]
            visited_count = 1
            
            while to_visit and visited_count < self.max_pages:
                url, depth = to_visit.pop(0)
                page_node = self.crawl_page(page, url, depth)
                
                if page_node:
                    visited_count += 1
                    # Add new links to queue
                    for link in page_node.links:
                        if self._normalize_url(link) not in self.visited_pages:
                            to_visit.append((link, depth + 1))
            
            # Phase 2: Authenticated crawl (if credentials provided)
            if login_credentials:
                print("[Phase 2] Attempting authenticated crawl...")
                self._attempt_login(page, login_credentials)
                self.current_auth_state = "authenticated"
                
                # Re-crawl with authentication
                auth_pages = self._crawl_authenticated(page)
            
            browser.close()
        
        print(f"Crawl complete: {len(self.pages)} pages, {len(self.endpoints)} endpoints")
        
        return {
            'pages': [self._page_to_dict(p) for p in self.pages],
            'endpoints': [self._endpoint_to_dict(e) for e in self.endpoints],
            'metadata': {
                'target_url': self.target_url,
                'pages_discovered': len(self.pages),
                'endpoints_discovered': len(self.endpoints),
                'max_depth_reached': max([0] + [i for i, _ in enumerate(self.pages)]),
                'auth_attempted': login_credentials is not None,
                'crawled_at': datetime.utcnow().isoformat()
            }
        }
    
    def _attempt_login(self, page: Page, credentials: Dict):
        """Attempt to login with provided credentials"""
        try:
            # Find login page
            login_pages = [p for p in self.pages if p.page_type == 'login']
            if not login_pages:
                print("No login page found")
                return False
            
            login_url = login_pages[0].url
            page.goto(login_url)
            
            # Fill login form
            page.fill('input[type="email"], input[name*="email"], input[name*="user"]', 
                     credentials.get('email', credentials.get('username', '')))
            page.fill('input[type="password"]', credentials.get('password', ''))
            page.click('button[type="submit"], input[type="submit"]')
            
            page.wait_for_timeout(3000)
            
            # Check if login succeeded
            if 'login' not in page.url.lower() and 'dashboard' in page.url.lower():
                print("Login successful")
                self.auth_cookies = page.context.cookies()
                return True
            else:
                print("Login failed")
                return False
                
        except Exception as e:
            print(f"Login error: {e}")
            return False
    
    def _crawl_authenticated(self, page: Page) -> List[PageNode]:
        """Crawl authenticated sections"""
        auth_pages = []
        
        # Look for dashboard/admin pages
        for page_node in self.pages:
            if page_node.is_admin and self._normalize_url(page_node.url) not in self.visited_pages:
                new_page = self.crawl_page(page, page_node.url, depth=1)
                if new_page:
                    auth_pages.append(new_page)
        
        return auth_pages
    
    def _page_to_dict(self, page: PageNode) -> Dict:
        """Convert PageNode to dictionary"""
        return {
            'url': page.url,
            'title': page.title,
            'page_type': page.page_type,
            'forms': page.forms,
            'buttons': page.buttons,
            'links': page.links,
            'requires_auth': page.requires_auth,
            'is_admin': page.is_admin
        }
    
    def _endpoint_to_dict(self, endpoint: CrawledEndpoint) -> Dict:
        """Convert CrawledEndpoint to dictionary"""
        return {
            'url': endpoint.url,
            'method': endpoint.method,
            'headers': endpoint.headers,
            'params': endpoint.params,
            'status_code': endpoint.status_code,
            'response_body': endpoint.response_body,
            'response_time_ms': endpoint.response_time_ms,
            'triggered_by': endpoint.triggered_by,
            'parent_page': endpoint.parent_page,
            'auth_state': endpoint.auth_state,
            'request_chain': endpoint.request_chain
        }


if __name__ == "__main__":
    # Test crawler
    crawler = EnhancedCrawler("http://localhost:3000", max_depth=3, max_pages=50)
    result = crawler.crawl()
    
    print(f"\nCrawl Results:")
    print(f"Pages: {len(result['pages'])}")
    print(f"Endpoints: {len(result['endpoints'])}")
    print(f"\nSample pages:")
    for page in result['pages'][:5]:
        print(f"  - {page['page_type']}: {page['url']}")
