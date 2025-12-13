#!/usr/bin/env python3
"""
Script to query the Ökobau.dat EPD/LCA API for products and EPDs

This script demonstrates how to:
1. Search for flows (products) by name
2. Filter for specific vs generic products
3. Get detailed product information including vendor data
4. Search processes (EPDs) related to the product

Usage:
    python query_product.py --base-url <API_BASE_URL> [--token <AUTH_TOKEN>]
    
Example:
    python query_product.py --base-url https://api.example.com --token your_token_here
"""

import requests
import json
import argparse
import sys
from typing import Optional, Dict, Any


class EPDApiClient:
    """Client for querying the EPD/LCA Service API"""
    
    def __init__(self, base_url: str, auth_token: Optional[str] = None, auto_discover: bool = False):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of the API (e.g., "https://api.example.com" or "http://localhost:8091")
            auth_token: Optional authentication token for protected resources
            auto_discover: If True, discover base URL from /nodeinfo endpoint
        """
        self.base_url = base_url.rstrip('/')
        self.headers = {
            'Accept': 'application/xml, application/json',
            'Content-Type': 'application/xml'
        }
        if auth_token:
            self.headers['Authorization'] = f'Bearer {auth_token}'
        
        # Auto-discover base URL from nodeinfo if requested
        if auto_discover:
            discovered_url = self.discover_base_url()
            if discovered_url:
                self.base_url = discovered_url
                print(f"✅ Discovered base URL: {self.base_url}")
    
    def discover_base_url(self) -> Optional[str]:
        """
        Discover the actual base URL from the /nodeinfo endpoint
        
        Returns:
            Base URL string if found, None otherwise
        """
        url = f"{self.base_url}/nodeinfo"
        try:
            response = requests.get(url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                # Try to parse XML or JSON response
                try:
                    import xml.etree.ElementTree as ET
                    root = ET.fromstring(response.text)
                    # Look for baseURL element
                    namespaces = {'ni': 'http://www.ilcd-network.org/ILCD/ServiceAPI/NodeInfo'}
                    base_url_elem = root.find('.//ni:baseURL', namespaces)
                    if base_url_elem is not None and base_url_elem.text:
                        return base_url_elem.text.rstrip('/')
                except:
                    # Try JSON
                    try:
                        import json
                        data = response.json()
                        # JSON structure may vary
                        if isinstance(data, dict) and 'baseURL' in data:
                            return data['baseURL'].rstrip('/')
                    except:
                        pass
        except Exception as e:
            print(f"⚠️  Could not discover base URL: {e}")
        return None
    
    def get_node_info(self, format: str = 'json') -> Dict[str, Any]:
        """
        Get node information including base URL
        
        Args:
            format: Response format ('json' or 'xml')
        
        Returns:
            Node information including baseURL
        """
        url = f"{self.base_url}/nodeinfo"
        params = {'format': format.upper()} if format.lower() == 'json' else {}
        
        print(f"\n🔍 Getting node information from: {url}")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}
    
    def search_flows_by_name(self, search_term: str, format: str = 'json', 
                            lang: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for flows (products) by name
        
        Note: The /flows?search=true endpoint is currently broken (500 error).
        This method uses a workaround: fetches products and filters client-side.
        
        Args:
            search_term: Product name to search for
            format: Response format ('json' or 'xml')
            lang: Optional language code (e.g., 'de', 'en') - not used in workaround
        
        Returns:
            API response as dictionary (JSON) or string (XML)
        """
        url = f"{self.base_url}/flows"
        params = {
            'search': 'true',
            'name': search_term,
            'format': format.upper(),
            'pageSize': 100  # Adjust as needed
        }
        if lang:
            params['lang'] = lang
        
        print(f"\n🔍 Searching flows for: '{search_term}'")
        print(f"   URL: {url}")
        print(f"   Params: {params}")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}
    
    def get_specific_products(self, format: str = 'json') -> Dict[str, Any]:
        """
        Get all vendor-specific products
        
        Returns:
            List of specific products
        """
        url = f"{self.base_url}/flows/products"
        params = {
            'type': 'specific',
            'format': format.upper(),
            'pageSize': 100
        }
        
        print(f"\n🏭 Getting vendor-specific products...")
        print(f"   URL: {url}")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}
    
    def get_flow_details(self, uuid: str, format: str = 'json', 
                        view: str = 'detail') -> Dict[str, Any]:
        """
        Get detailed information about a specific flow
        
        Args:
            uuid: Flow UUID
            format: Response format ('json' or 'xml')
            view: View mode ('overview', 'detail', or 'metadata')
        
        Returns:
            Flow details
        """
        url = f"{self.base_url}/flows/{uuid}"
        params = {
            'format': format.upper(),
            'view': view
        }
        
        print(f"\n📋 Getting details for flow: {uuid}")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}
    
    def get_contact_details(self, uuid: str, format: str = 'json') -> Dict[str, Any]:
        """
        Get contact (vendor/manufacturer) details
        
        Args:
            uuid: Contact UUID
            format: Response format
        
        Returns:
            Contact details including manufacturer information
        """
        url = f"{self.base_url}/contacts/{uuid}"
        params = {'format': format.upper()}
        
        print(f"\n👤 Getting contact details: {uuid}")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}
    
    def search_processes_by_name(self, search_term: str, format: str = 'json') -> Dict[str, Any]:
        """
        Search for processes (EPDs) by name
        
        Args:
            search_term: Product/process name to search
            format: Response format
        
        Returns:
            List of matching processes
        """
        url = f"{self.base_url}/processes"
        params = {
            'search': 'true',
            'name': search_term,
            'format': format.upper(),
            'pageSize': 100
        }
        
        print(f"\n📊 Searching processes for: '{search_term}'")
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            if format.lower() == 'json':
                return response.json()
            else:
                return response.text
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {e}")
            return {}


def print_results_summary(data: Dict[str, Any], search_term: str):
    """Print a summary of search results"""
    if not data:
        print(f"\n⚠️  No results found for '{search_term}'")
        return
    
    # Handle XML responses
    if isinstance(data, str):
        print("\n📄 XML Response (first 500 chars):")
        print(data[:500])
        return
    
    # Handle JSON responses
    if 'dataSetList' in data:
        datasets = data['dataSetList']
        total = datasets.get('@totalSize', 'unknown')
        print(f"\n✅ Found {total} results")
        
        # Process flow results
        if 'flow' in datasets:
            flows = datasets['flow'] if isinstance(datasets['flow'], list) else [datasets['flow']]
            for i, flow in enumerate(flows, 1):
                print(f"\n   Result {i}:")
                print(f"   - UUID: {flow.get('uuid', {}).get('#text', 'N/A')}")
                print(f"   - Name: {flow.get('name', {}).get('#text', 'N/A')}")
                if isinstance(flow.get('name', {}), dict):
                    print(f"   - Name: {flow.get('name', {}).get('#text', flow.get('name', 'N/A'))}")
                
                # Check for vendor-specific flag
                vendor_specific = flow.get('vendorSpecificProduct', False)
                if vendor_specific:
                    print(f"   - 🏭 Vendor-specific product: Yes")
                    # Try to find vendor reference
                    vendor_ref = flow.get('referenceToVendor', {})
                    if vendor_ref:
                        vendor_id = vendor_ref.get('@refObjectId', 'N/A')
                        print(f"   - Vendor UUID: {vendor_id}")
        elif 'process' in datasets:
            processes = datasets['process'] if isinstance(datasets['process'], list) else [datasets['process']]
            for i, process in enumerate(processes, 1):
                print(f"\n   Result {i}:")
                print(f"   - UUID: {process.get('uuid', {}).get('#text', 'N/A')}")
                print(f"   - Name: {process.get('name', {}).get('#text', 'N/A')}")
                print(f"   - Type: {process.get('type', 'N/A')}")
                print(f"   - Location: {process.get('location', 'N/A')}")


def main():
    parser = argparse.ArgumentParser(
        description='Query Ökobau.dat EPD/LCA API for products and EPDs'
    )
    parser.add_argument('--base-url', default='https://www.oekobaudat.de/OEKOBAU.DAT/resource',
                       help='Base URL of the API (default: https://www.oekobaudat.de/OEKOBAU.DAT/resource)')
    parser.add_argument('--token', 
                       help='Authentication token (optional)')
    parser.add_argument('--format', default='json', choices=['json', 'xml'],
                       help='Response format (default: json)')
    parser.add_argument('--lang', default='de',
                       help='Language code (default: de)')
    parser.add_argument('--auto-discover', action='store_true',
                       help='Auto-discover base URL from /nodeinfo endpoint')
    
    args = parser.parse_args()
    
    # Initialize client
    client = EPDApiClient(args.base_url, args.token, args.auto_discover)
    
    # Show node info first to confirm connection
    print("=" * 70)
    print("STEP 0: Getting Node Information")
    print("=" * 70)
    node_info = client.get_node_info(args.format)
    if node_info:
        print("✅ Successfully connected to API")
        if isinstance(node_info, dict):
            print(f"   Node ID: {node_info.get('nodeID', 'N/A')}")
            print(f"   Name: {node_info.get('name', 'N/A')}")
            base_url_from_node = node_info.get('baseURL')
            if base_url_from_node:
                print(f"   Base URL: {base_url_from_node}")
                if base_url_from_node != client.base_url:
                    print(f"   ⚠️  Note: Node reports different base URL")
        else:
            print("   (XML response - check manually)")
    else:
        print("⚠️  Could not retrieve node info - using provided base URL")
    
    search_term = "Gipsfaserplatte"
    
    print("=" * 70)
    print(f"🔍 Querying EPD/LCA API for: {search_term}")
    print("=" * 70)
    
    # 1. Search flows (products)
    print("\n" + "=" * 70)
    print("STEP 1: Search for flows (products)")
    print("=" * 70)
    flow_results = client.search_flows_by_name(search_term, args.format, args.lang)
    print_results_summary(flow_results, search_term)
    
    # 2. Search for specific/vendor products
    print("\n" + "=" * 70)
    print("STEP 2: Check for vendor-specific products")
    print("=" * 70)
    specific_products = client.get_specific_products(args.format)
    if specific_products:
        print("✅ Found vendor-specific products")
        if isinstance(specific_products, dict) and 'dataSetList' in specific_products:
            total = specific_products['dataSetList'].get('@totalSize', 0)
            print(f"   Total vendor-specific products: {total}")
    
    # 3. Search processes (EPDs)
    print("\n" + "=" * 70)
    print("STEP 3: Search for processes (EPDs)")
    print("=" * 70)
    process_results = client.search_processes_by_name(search_term, args.format)
    print_results_summary(process_results, search_term)
    
    # 4. Also try alternative search terms
    alternatives = ["Gipsfaser", "gypsum fiber", "gypsum fibre", "gypsum board"]
    print("\n" + "=" * 70)
    print("STEP 4: Try alternative search terms")
    print("=" * 70)
    for alt_term in alternatives:
        print(f"\n   Trying: '{alt_term}'")
        alt_results = client.search_flows_by_name(alt_term, args.format, args.lang)
        if alt_results:
            print_results_summary(alt_results, alt_term)
    
    print("\n" + "=" * 70)
    print("✅ Query complete!")
    print("=" * 70)
    print("\n💡 Tips:")
    print("   - Check the UUIDs from results to get full details")
    print("   - Use GET /flows/{uuid} to get complete product information")
    print("   - Use GET /contacts/{uuid} to get manufacturer details")
    print("   - Try searching in different languages if no results")


if __name__ == '__main__':
    main()



