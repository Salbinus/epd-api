#!/usr/bin/env python3
"""
Extract and display detailed information about vendor-specific products found in Ökobau.dat

This script takes the UUIDs from vendor-specific products and retrieves their full details.
"""

import requests
import json
import sys
from typing import Dict, Any, Optional
from query_gipsfaserplatte import EPDApiClient


def get_vendor_products(base_url: str, format: str = 'json') -> Dict[str, Any]:
    """Get all vendor-specific products"""
    client = EPDApiClient(base_url)
    return client.get_specific_products(format)


def get_product_details(client: EPDApiClient, uuid: str, format: str = 'json') -> Dict[str, Any]:
    """Get detailed information about a specific product"""
    return client.get_flow_details(uuid, format=format, view='detail')


def get_vendor_info(client: EPDApiClient, vendor_uuid: str, format: str = 'json') -> Dict[str, Any]:
    """Get vendor/manufacturer information"""
    return client.get_contact_details(vendor_uuid, format=format)


def display_product_summary(product: Dict[str, Any], index: int = None):
    """Display a summary of product information"""
    idx = f"{index}. " if index else ""
    
    # Handle different response formats
    uuid = product.get('uuid', 'N/A')
    uuid_text = uuid if isinstance(uuid, str) else (uuid.get('#text', 'N/A') if isinstance(uuid, dict) else str(uuid))
    
    name = product.get('name', 'N/A')
    if isinstance(name, dict):
        name_text = name.get('#text', 'N/A')
        lang = name.get('@xml:lang', 'unknown')
    else:
        name_text = name
    
    print(f"\n{idx}Product:")
    print(f"   UUID: {uuid_text}")
    print(f"   Name: {name_text}")
    
    # Version
    version = product.get('version') or product.get('dataSetVersion', {})
    version_text = version if isinstance(version, str) else (version.get('#text', 'N/A') if isinstance(version, dict) else 'N/A')
    print(f"   Version: {version_text}")
    
    # Type
    product_type = product.get('type', '')
    if product_type:
        print(f"   Type: {product_type}")
    
    # Reference property
    ref_prop = product.get('refProp', '')
    if ref_prop:
        ref_unit = product.get('refPropUnit', '')
        print(f"   Reference Property: {ref_prop} ({ref_unit})")
    
    return uuid_text


def display_detailed_product(product_details: Dict[str, Any]):
    """Display detailed product information"""
    print("\n" + "="*70)
    print("DETAILED PRODUCT INFORMATION")
    print("="*70)
    
    if isinstance(product_details, str):
        print("XML Response (first 1000 chars):")
        print(product_details[:1000])
        return
    
    # Extract key information
    flow_info = product_details.get('flowInformation', {})
    data_set_info = flow_info.get('dataSetInformation', {})
    
    # UUID
    uuid = data_set_info.get('UUID', {})
    uuid_text = uuid.get('#text', 'N/A') if isinstance(uuid, dict) else uuid
    print(f"\nUUID: {uuid_text}")
    
    # Name
    name = data_set_info.get('name', {})
    if isinstance(name, dict):
        base_names = name.get('baseName', [])
        if not isinstance(base_names, list):
            base_names = [base_names]
        print("\nNames:")
        for bn in base_names:
            if isinstance(bn, dict):
                lang = bn.get('@xml:lang', 'unknown')
                text = bn.get('#text', '')
                print(f"   [{lang}]: {text}")
    
    # Classification
    classification = data_set_info.get('classificationInformation', {})
    if classification:
        print("\nClassification:")
        classes = classification.get('classification', [])
        if not isinstance(classes, list):
            classes = [classes]
        for cls in classes:
            if isinstance(cls, dict):
                level = cls.get('@level', '')
                class_name = cls.get('#text', cls.get('class', 'N/A'))
                print(f"   Level {level}: {class_name}")
    
    # Geography
    geography = flow_info.get('geography', {})
    if geography:
        location = geography.get('locationOfSupply', {})
        if location:
            if isinstance(location, dict):
                lang = location.get('@xml:lang', 'unknown')
                text = location.get('#text', '')
                print(f"\nLocation: [{lang}] {text}")
    
    # Technology
    technology = flow_info.get('technology', {})
    if technology:
        tech_desc = technology.get('technologicalApplicability', {})
        if tech_desc:
            if isinstance(tech_desc, dict):
                text = tech_desc.get('#text', '')
                lang = tech_desc.get('@xml:lang', 'unknown')
                print(f"\nTechnical Application: [{lang}] {text[:200]}...")
    
    # Flow Properties
    flow_props = product_details.get('flowProperties', {})
    if flow_props:
        props = flow_props.get('flowProperty', [])
        if not isinstance(props, list):
            props = [props]
        if props:
            print("\nFlow Properties:")
            for prop in props[:5]:  # Show first 5
                if isinstance(prop, dict):
                    fp_ref = prop.get('referenceToFlowPropertyDataSet', {})
                    if fp_ref:
                        desc = fp_ref.get('shortDescription', {})
                        if isinstance(desc, dict):
                            text = desc.get('#text', '')
                            mean_val = prop.get('meanValue', 'N/A')
                            print(f"   - {text}: {mean_val}")


def main():
    base_url = "https://www.oekobaudat.de/OEKOBAU.DAT/resource"
    
    print("="*70)
    print("Fetching Vendor-Specific Products from Ökobau.dat")
    print("="*70)
    
    # Get vendor-specific products
    print("\n1. Getting vendor-specific products...")
    products_result = get_vendor_products(base_url, format='json')
    
    # Handle different response formats
    if isinstance(products_result, dict):
        # New format: {"data": [...], "totalCount": ...}
        if 'data' in products_result:
            flows = products_result['data']
            total = products_result.get('totalCount', len(flows))
            print(f"✅ Found {total} vendor-specific products")
        # Old format: {"dataSetList": {"flow": [...]}}
        elif 'dataSetList' in products_result:
            datasets = products_result['dataSetList']
            total = datasets.get('@totalSize', '0')
            print(f"✅ Found {total} vendor-specific products")
            flows = datasets.get('flow', [])
            if not isinstance(flows, list):
                flows = [flows]
        else:
            print("❌ Unexpected response format")
            print(f"Response keys: {list(products_result.keys())}")
            print(f"Response sample: {json.dumps(products_result, indent=2)[:500]}")
            return
    else:
        print("❌ Invalid response type")
        return
    
    if not flows:
        print("⚠️  No flow data found")
        return
    
    print(f"\n2. Displaying summary of {len(flows)} products:")
    print("-"*70)
    
    product_uuids = []
    vendor_uuids = []
    
    # Display summaries and collect UUIDs
    for i, flow in enumerate(flows[:20], 1):  # Show first 20
        uuid = display_product_summary(flow, index=i)
        product_uuids.append(uuid)
        
        # Collect vendor UUID if available
        vendor_ref = flow.get('referenceToVendor', {})
        if vendor_ref:
            vendor_id = vendor_ref.get('@refObjectId')
            if vendor_id and vendor_id not in vendor_uuids:
                vendor_uuids.append(vendor_id)
    
    if len(flows) > 20:
        print(f"\n... and {len(flows) - 20} more products")
    
    # Ask user if they want details
    print("\n" + "="*70)
    if len(product_uuids) > 0:
        print(f"\n3. Get detailed information?")
        print(f"   Found {len(product_uuids)} product UUIDs")
        
        # Get details for first product as example
        if product_uuids:
            print(f"\n   Getting details for first product (UUID: {product_uuids[0][:8]}...)")
            client = EPDApiClient(base_url)
            details = get_product_details(client, product_uuids[0])
            display_detailed_product(details)
        
        # Get vendor info if available
        if vendor_uuids:
            print("\n" + "="*70)
            print(f"4. Getting vendor information...")
            print(f"   Found {len(vendor_uuids)} unique vendors")
            
            client = EPDApiClient(base_url)
            for i, vendor_uuid in enumerate(vendor_uuids[:3], 1):  # Show first 3 vendors
                print(f"\n   Vendor {i} (UUID: {vendor_uuid[:8]}...):")
                vendor_info = get_vendor_info(client, vendor_uuid)
                
                if isinstance(vendor_info, dict):
                    contact_info = vendor_info.get('contactInformation', {})
                    data_set = contact_info.get('dataSetInformation', {})
                    name = data_set.get('name', {})
                    
                    if isinstance(name, dict):
                        base_name = name.get('baseName', {})
                        if isinstance(base_name, dict):
                            vendor_name = base_name.get('#text', 'N/A')
                            print(f"      Name: {vendor_name}")
    
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Total products found: {total}")
    print(f"Products displayed: {len(flows)}")
    print(f"Unique vendors: {len(vendor_uuids)}")
    
    if product_uuids:
        print(f"\n💡 To get details for a specific product:")
        print(f"   python query_gipsfaserplatte.py")
        print(f"   Then use: GET /flows/{product_uuids[0]}")
        
        print(f"\n💡 To search for a specific product by name:")
        print(f"   python query_gipsfaserplatte.py --lang de")


if __name__ == '__main__':
    main()

