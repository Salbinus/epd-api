#!/usr/bin/env python3
"""
Search Ökobau.dat for YOUR specific products

Usage:
    python search_your_products.py "Product Name"
    python search_your_products.py "Beton" "Gips" "Dämmung"
    
Or add your products to search_products.txt (one per line)
"""

import sys
from query_gipsfaserplatte import EPDApiClient
import json


def search_product(client: EPDApiClient, product_name: str, lang: str = 'de'):
    """Search for a product and return results"""
    print(f"\n{'='*70}")
    print(f"Searching for: '{product_name}'")
    print('='*70)
    
    # Search flows (products)
    flow_results = client.search_flows_by_name(product_name, format='json', lang=lang)
    
    # Search processes (EPDs)
    process_results = client.search_processes_by_name(product_name, format='json')
    
    return {
        'product_name': product_name,
        'flows': flow_results,
        'processes': process_results
    }


def display_search_results(results: dict):
    """Display search results in a readable format"""
    product_name = results['product_name']
    flows = results['flows']
    processes = results['processes']
    
    # Display flow (product) results
    print(f"\n📦 PRODUCTS (Flows) found:")
    if isinstance(flows, dict):
        if 'dataSetList' in flows:
            flow_list = flows['dataSetList'].get('flow', [])
            if not isinstance(flow_list, list):
                flow_list = [flow_list]
            
            if flow_list:
                print(f"   Found {len(flow_list)} product(s):")
                for i, flow in enumerate(flow_list[:10], 1):  # Show first 10
                    uuid = flow.get('uuid', {})
                    uuid_text = uuid.get('#text', 'N/A') if isinstance(uuid, dict) else uuid
                    
                    name = flow.get('name', {})
                    name_text = name.get('#text', 'N/A') if isinstance(name, dict) else name
                    
                    version = flow.get('dataSetVersion', {})
                    version_text = version.get('#text', 'N/A') if isinstance(version, dict) else version
                    
                    print(f"   {i}. {name_text}")
                    print(f"      UUID: {uuid_text}")
                    print(f"      Version: {version_text}")
                    
                    # Check if vendor-specific
                    vendor_specific = flow.get('vendorSpecificProduct')
                    if vendor_specific:
                        vendor_ref = flow.get('referenceToVendor', {})
                        if vendor_ref:
                            vendor_id = vendor_ref.get('@refObjectId', '')
                            print(f"      🏭 Vendor-specific (Vendor UUID: {vendor_id[:8]}...)")
        elif 'data' in flows:
            # New format
            flow_list = flows['data']
            print(f"   Found {len(flow_list)} product(s):")
            for i, flow in enumerate(flow_list[:10], 1):
                print(f"   {i}. {flow.get('name', 'N/A')}")
                print(f"      UUID: {flow.get('uuid', 'N/A')}")
                print(f"      Version: {flow.get('version', 'N/A')}")
                if flow.get('type'):
                    print(f"      Type: {flow.get('type')}")
    else:
        print("   No products found or unexpected format")
    
    # Display process (EPD) results
    print(f"\n📊 EPDs (Processes) found:")
    if isinstance(processes, dict):
        if 'dataSetList' in processes:
            process_list = processes['dataSetList'].get('process', [])
            if not isinstance(process_list, list):
                process_list = [process_list]
            
            if process_list:
                print(f"   Found {len(process_list)} EPD(s):")
                for i, process in enumerate(process_list[:10], 1):  # Show first 10
                    uuid = process.get('uuid', {})
                    uuid_text = uuid.get('#text', 'N/A') if isinstance(uuid, dict) else uuid
                    
                    name = process.get('name', {})
                    name_text = name.get('#text', 'N/A') if isinstance(name, dict) else name
                    
                    print(f"   {i}. {name_text}")
                    print(f"      UUID: {uuid_text}")
            else:
                print("   No EPDs found")
        elif 'data' in processes:
            # New format
            process_list = processes['data']
            if process_list:
                print(f"   Found {len(process_list)} EPD(s):")
                for i, process in enumerate(process_list[:10], 1):
                    print(f"   {i}. {process.get('name', 'N/A')}")
                    print(f"      UUID: {process.get('uuid', 'N/A')}")
    else:
        print("   No EPDs found or unexpected format")


def get_product_details(client: EPDApiClient, uuid: str):
    """Get detailed information about a product"""
    print(f"\n🔍 Getting details for UUID: {uuid[:8]}...")
    details = client.get_flow_details(uuid, format='json', view='detail')
    return details


def main():
    base_url = "https://www.oekobaudat.de/OEKOBAU.DAT/resource"
    client = EPDApiClient(base_url)
    
    # Get search terms from command line or file
    if len(sys.argv) > 1:
        search_terms = sys.argv[1:]
    else:
        # Try to read from file
        try:
            with open('search_products.txt', 'r') as f:
                search_terms = [line.strip() for line in f if line.strip()]
            print(f"📝 Read {len(search_terms)} products from search_products.txt")
        except FileNotFoundError:
            print("Usage: python search_your_products.py 'Product Name'")
            print("   Or create search_products.txt with one product per line")
            print("\nExample:")
            print("   python search_your_products.py 'Beton' 'Gipsfaserplatte'")
            return
    
    # Search for each product
    all_results = []
    for term in search_terms:
        results = search_product(client, term)
        display_search_results(results)
        all_results.append(results)
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Searched for {len(search_terms)} product(s)")
    print(f"\n💡 Next steps:")
    print(f"   1. Note the UUIDs of products that match your inventory")
    print(f"   2. Get full details: python -c \"from query_gipsfaserplatte import EPDApiClient; client = EPDApiClient('{base_url}'); print(client.get_flow_details('YOUR_UUID', format='json'))\"")
    print(f"   3. Create a mapping: Your Product → Ökobau.dat UUID")
    print(f"   4. Use UUIDs to query environmental data when needed")


if __name__ == '__main__':
    main()

