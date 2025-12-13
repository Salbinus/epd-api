#!/usr/bin/env python3
"""
Extract environmental impact data (GWP, AP, EP, etc.) from Ökobau.dat EPDs

Usage:
    python get_environmental_data.py "Product Name"
    python get_environmental_data.py --uuid PRODUCT_UUID
    python get_environmental_data.py --epd-uuid EPD_UUID
"""

import sys
import json
import argparse
from query_product import EPDApiClient
from typing import Dict, Any, List, Optional, Tuple


def get_epd_for_product(client: EPDApiClient, product_name: str) -> Optional[str]:
    """Find EPD (process) UUID for a product name"""
    print(f"🔍 Searching for EPD: '{product_name}'...")
    
    # Search for processes (EPDs)
    results = client.search_processes_by_name(product_name, format='json')
    
    if isinstance(results, dict):
        if 'dataSetList' in results:
            process_list = results['dataSetList'].get('process', [])
            if not isinstance(process_list, list):
                process_list = [process_list]
            
            if process_list:
                uuid = process_list[0].get('uuid', {})
                uuid_text = uuid.get('#text', '') if isinstance(uuid, dict) else uuid
                return uuid_text
        elif 'data' in results:
            process_list = results['data']
            if process_list:
                return process_list[0].get('uuid', '')
    
    return None


def extract_environmental_indicators(epd_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract environmental indicators from EPD data"""
    indicators = []
    
    # Look for LCIAResults section
    lcia_results = epd_data.get('LCIAResults', {})
    if not lcia_results:
        return indicators
    
    # Handle different possible structures
    result_list = lcia_results.get('LCIAResult', [])
    if not isinstance(result_list, list):
        result_list = [result_list]
    
    for result in result_list:
        if not isinstance(result, dict):
            continue
        
        # Get method reference (indicator name)
        method_ref = result.get('referenceToLCIAMethodDataSet', {})
        indicator_name = "Unknown"
        
        if isinstance(method_ref, dict):
            short_desc = method_ref.get('shortDescription', [])
            if isinstance(short_desc, list):
                # Find English or German name
                for desc in short_desc:
                    if isinstance(desc, dict):
                        lang = desc.get('lang', '')
                        value = desc.get('value', '')
                        if lang == 'en' or (lang == 'de' and indicator_name == "Unknown"):
                            indicator_name = value
            elif isinstance(short_desc, dict):
                indicator_name = short_desc.get('#text', short_desc.get('value', 'Unknown'))
            elif isinstance(short_desc, str):
                indicator_name = short_desc
        
        # Extract amounts by module - NEW API FORMAT
        amounts_by_module = {}
        other = result.get('other', {}) or result.get('common:other', {})
        
        if isinstance(other, dict):
            # New format: other.anies[] with {value, module}
            anies = other.get('anies', [])
            if isinstance(anies, list):
                unit = "N/A"
                for item in anies:
                    if isinstance(item, dict):
                        # Check if it's a unit reference
                        if item.get('name') == 'referenceToUnitGroupDataSet':
                            unit_val = item.get('value', {})
                            if isinstance(unit_val, dict):
                                unit_desc = unit_val.get('shortDescription', [])
                                if isinstance(unit_desc, list):
                                    for desc in unit_desc:
                                        if isinstance(desc, dict) and desc.get('lang') == 'en':
                                            unit = desc.get('value', 'N/A')
                                elif isinstance(unit_desc, dict):
                                    unit = unit_desc.get('#text', unit_desc.get('value', 'N/A'))
                        # Otherwise it's an amount with module
                        elif 'module' in item and 'value' in item:
                            module = item.get('module', '')
                            value_str = item.get('value', '')
                            try:
                                value = float(value_str)
                                amounts_by_module[module] = value
                            except (ValueError, TypeError):
                                pass
            
            # OLD FORMAT: XML-style epd:amount elements
            if not amounts_by_module:
                amounts = other.get('amount', []) or other.get('epd:amount', [])
                if not isinstance(amounts, list):
                    amounts = [amounts]
                
                for amount_elem in amounts:
                    if isinstance(amount_elem, dict):
                        module = amount_elem.get('@module', '') or amount_elem.get('module', '')
                        scenario = amount_elem.get('@scenario', '') or amount_elem.get('scenario', '')
                        value = amount_elem.get('#text', '') or amount_elem.get('@value', '') or amount_elem.get('value', '')
                        
                        try:
                            value = float(value) if value else None
                            if value is not None:
                                key = f"{module}" + (f" ({scenario})" if scenario else "")
                                amounts_by_module[key] = value
                        except (ValueError, TypeError):
                            pass
        
        # Get unit from result if not found above
        if amounts_by_module and amounts_by_module.get('unit', None) is None:
            # Try to find unit in the anies array
            if isinstance(other, dict):
                anies = other.get('anies', [])
                if isinstance(anies, list):
                    for item in anies:
                        if isinstance(item, dict) and item.get('name') == 'referenceToUnitGroupDataSet':
                            unit_val = item.get('value', {})
                            if isinstance(unit_val, dict):
                                unit_desc = unit_val.get('shortDescription', [])
                                if isinstance(unit_desc, list):
                                    for desc in unit_desc:
                                        if isinstance(desc, dict):
                                            unit = desc.get('value', unit)
                                break
        
        # Also check meanAmount
        mean_amount = result.get('meanAmount', None)
        if mean_amount is not None:
            try:
                mean_amount = float(mean_amount)
            except (ValueError, TypeError):
                mean_amount = None
        
        if amounts_by_module or mean_amount is not None:
            indicators.append({
                'name': indicator_name,
                'unit': unit,
                'modules': amounts_by_module,
                'meanAmount': mean_amount
            })
    
    return indicators


def extract_exchanges(epd_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extract resource flows and exchanges from EPD"""
    exchanges = []
    
    exchanges_section = epd_data.get('exchanges', {})
    if not exchanges_section:
        return exchanges
    
    exchange_list = exchanges_section.get('exchange', [])
    if not isinstance(exchange_list, list):
        exchange_list = [exchange_list]
    
    for exchange in exchange_list:
        if not isinstance(exchange, dict):
            continue
        
        # Get flow reference
        flow_ref = exchange.get('referenceToFlowDataSet', {})
        flow_name = "Unknown"
        
        if isinstance(flow_ref, dict):
            short_desc = flow_ref.get('shortDescription', {})
            if isinstance(short_desc, list):
                # List of description objects (different languages)
                for desc in short_desc:
                    if isinstance(desc, dict):
                        flow_name = desc.get('#text', desc.get('value', flow_name))
                        if desc.get('@xml:lang') == 'en' or desc.get('lang') == 'en':
                            break
            elif isinstance(short_desc, dict):
                flow_name = short_desc.get('#text', short_desc.get('value', 'Unknown'))
            elif isinstance(short_desc, str):
                flow_name = short_desc
        
        # Get direction
        direction = exchange.get('exchangeDirection', 'Unknown')
        
        # Get amounts by module
        amounts_by_module = {}
        other = exchange.get('common:other', {}) or exchange.get('other', {})
        unit = "N/A"
        
        if isinstance(other, dict):
            # Try to get unit first
            unit_ref = other.get('referenceToUnitGroupDataSet', {}) or other.get('epd:referenceToUnitGroupDataSet', {})
            if isinstance(unit_ref, dict):
                unit_desc = unit_ref.get('shortDescription', {})
                if isinstance(unit_desc, dict):
                    unit = unit_desc.get('#text', 'N/A')
                elif isinstance(unit_desc, list):
                    for desc in unit_desc:
                        if isinstance(desc, dict):
                            unit = desc.get('#text', desc.get('value', unit))
                            if desc.get('@xml:lang') == 'en' or desc.get('lang') == 'en':
                                break
                elif isinstance(unit_desc, str):
                    unit = unit_desc
            
            # Get amounts
            amounts = other.get('amount', []) or other.get('epd:amount', [])
            if not isinstance(amounts, list):
                amounts = [amounts]
            
            for amt in amounts:
                if isinstance(amt, dict):
                    module = amt.get('@module', '') or amt.get('module', '')
                    scenario = amt.get('@scenario', '') or amt.get('scenario', '')
                    value = amt.get('#text', '') or amt.get('@value', '') or amt.get('value', '')
                    
                    try:
                        value = float(value) if value else 0.0
                    except (ValueError, TypeError):
                        value = None
                    
                    key = f"{module}" + (f" ({scenario})" if scenario else "")
                    amounts_by_module[key] = value
        
        mean_amount = exchange.get('meanAmount', None)
        if mean_amount is not None:
            try:
                mean_amount = float(mean_amount)
            except (ValueError, TypeError):
                mean_amount = None
        
        exchanges.append({
            'name': flow_name,
            'direction': direction,
            'modules': amounts_by_module,
            'meanAmount': mean_amount,
            'unit': unit
        })
    
    return exchanges


def extract_mfr_data(epd_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract all candidate Materials for Recycling (MFR) exchange data from EPD.
    
    Args:
        epd_data: Full EPD data dictionary
    
    Returns:
        List of dictionaries with MFR candidate data, each including:
        - All exchange data (name, direction, modules, unit, etc.)
        - match_confidence: 'exact' (contains "(MFR)") or 'keyword' (contains recycling keywords)
        Sorted by confidence (exact matches first)
    """
    exchanges = extract_exchanges(epd_data)
    candidates = []
    
    # Look for MFR exchange
    mfr_keywords = ['mfr', 'materials for recycling', 'stoffe zum recycling', 'recycling']
    
    for exchange in exchanges:
        flow_name = exchange.get('name', '').lower()
        
        # Check if it matches MFR criteria
        has_keyword = any(keyword in flow_name for keyword in mfr_keywords)
        has_mfr_tag = '(mfr)' in flow_name
        
        if has_keyword:
            # Determine match confidence
            if has_mfr_tag:
                match_confidence = 'exact'
            else:
                match_confidence = 'keyword'
            
            # Add match confidence to exchange data
            exchange_with_confidence = exchange.copy()
            exchange_with_confidence['match_confidence'] = match_confidence
            candidates.append(exchange_with_confidence)
    
    # Sort by confidence: exact matches first
    candidates.sort(key=lambda x: 0 if x.get('match_confidence') == 'exact' else 1)
    
    return candidates


def select_best_mfr_candidate(mfr_candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Select the best MFR candidate from a list of candidates.
    
    Priority order:
    1. Exact match with A1-A3 module value
    2. Exact match with any module value
    3. Keyword match with A1-A3 module value
    4. First keyword match with any module value
    5. None if no candidates
    
    Args:
        mfr_candidates: List of MFR candidate dictionaries
    
    Returns:
        Best MFR candidate dictionary or None
    """
    if not mfr_candidates:
        return None
    
    # Try exact match with A1-A3
    for candidate in mfr_candidates:
        if candidate.get('match_confidence') == 'exact':
            modules = candidate.get('modules', {})
            for mod_key in modules.keys():
                if 'A1-A3' in mod_key and modules[mod_key] is not None:
                    return candidate
    
    # Try exact match with any module
    for candidate in mfr_candidates:
        if candidate.get('match_confidence') == 'exact':
            modules = candidate.get('modules', {})
            if any(v is not None for v in modules.values()):
                return candidate
    
    # Try keyword match with A1-A3
    for candidate in mfr_candidates:
        if candidate.get('match_confidence') == 'keyword':
            modules = candidate.get('modules', {})
            for mod_key in modules.keys():
                if 'A1-A3' in mod_key and modules[mod_key] is not None:
                    return candidate
    
    # Return first candidate with any module value
    for candidate in mfr_candidates:
        modules = candidate.get('modules', {})
        if any(v is not None for v in modules.values()):
            return candidate
    
    # Return first candidate if nothing else matches
    return mfr_candidates[0] if mfr_candidates else None


def extract_gwp_total_cradle_to_gate(indicators: List[Dict[str, Any]]) -> Tuple[Optional[float], Optional[str]]:
    """
    Extract GWP total value for cradle-to-gate (A1-A3 module).
    
    Args:
        indicators: List of indicator dictionaries
    
    Returns:
        Tuple of (gwp_value, gwp_unit) or (None, None) if not found
    """
    # Look for GWP-total indicator
    gwp_keywords = ['gwp-total', 'global warming potential total', 'treibhauspotential']
    
    for indicator in indicators:
        name = indicator.get('name', '').lower()
        if any(keyword in name for keyword in gwp_keywords) and 'total' in name:
            unit = indicator.get('unit', 'N/A')
            modules = indicator.get('modules', {})
            
            # Priority 1: Look for A1-A3 module
            for mod_key, value in modules.items():
                if 'A1-A3' in mod_key and value is not None:
                    # Check if there's a scenario - prefer scenarios without specific scenarios
                    if '(' not in mod_key or 'scenario' not in mod_key.lower():
                        return (value, unit)
            
            # Priority 2: Try A1, A2, A3 individually
            for module in ['A1', 'A2', 'A3']:
                for mod_key, value in modules.items():
                    if module in mod_key and value is not None and 'A1-A3' not in mod_key:
                        if '(' not in mod_key or 'scenario' not in mod_key.lower():
                            return (value, unit)
            
            # Priority 3: Any A1-A3 with scenario
            for mod_key, value in modules.items():
                if 'A1-A3' in mod_key and value is not None:
                    return (value, unit)
            
            # Priority 4: Any module value
            for mod_key, value in modules.items():
                if value is not None:
                    return (value, unit)
            
            # Priority 5: Use meanAmount if available
            mean_amount = indicator.get('meanAmount')
            if mean_amount is not None:
                return (mean_amount, unit)
    
    return (None, None)


def extract_mfr_value_cradle_to_gate(mfr_candidate: Dict[str, Any]) -> Tuple[Optional[float], Optional[str]]:
    """
    Extract MFR value for cradle-to-gate (A1-A3 module) from MFR candidate.
    
    Args:
        mfr_candidate: MFR candidate dictionary
    
    Returns:
        Tuple of (mfr_value, mfr_unit) or (None, None) if not found
    """
    if not mfr_candidate:
        return (None, None)
    
    unit = mfr_candidate.get('unit', 'kg')
    modules = mfr_candidate.get('modules', {})
    
    # Priority 1: Look for A1-A3 module without scenario
    for mod_key, value in modules.items():
        if 'A1-A3' in mod_key and value is not None:
            if '(' not in mod_key or 'scenario' not in mod_key.lower():
                return (value, unit)
    
    # Priority 2: Any A1-A3 module
    for mod_key, value in modules.items():
        if 'A1-A3' in mod_key and value is not None:
            return (value, unit)
    
    # Priority 3: Try A1, A2, A3 individually
    for module in ['A1', 'A2', 'A3']:
        for mod_key, value in modules.items():
            if module in mod_key and value is not None and 'A1-A3' not in mod_key:
                return (value, unit)
    
    # Priority 4: Any module value
    for mod_key, value in modules.items():
        if value is not None:
            return (value, unit)
    
    # Priority 5: Use meanAmount if available
    mean_amount = mfr_candidate.get('meanAmount')
    if mean_amount is not None:
        return (mean_amount, unit)
    
    return (None, None)


def prepare_db_row(indicators: List[Dict[str, Any]], mfr_candidates: List[Dict[str, Any]], 
                   obd_uuid: str, material_id: Optional[str] = None, 
                   mat_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Prepare a database row from EPD data.
    
    Args:
        indicators: List of environmental indicator dictionaries
        mfr_candidates: List of MFR candidate dictionaries
        obd_uuid: EPD UUID from Ökobau.dat
        material_id: Optional material ID
        mat_name: Optional material name
    
    Returns:
        Dictionary matching database schema
    """
    # Extract GWP total (cradle-to-gate A1-A3)
    gwp_total, gwp_unit = extract_gwp_total_cradle_to_gate(indicators)
    
    # Select best MFR candidate and extract value
    best_mfr = select_best_mfr_candidate(mfr_candidates)
    mfr_value, mfr_unit = extract_mfr_value_cradle_to_gate(best_mfr)
    
    return {
        'obd_uuid': obd_uuid,
        'material_id': material_id,
        'mat_name': mat_name,
        'gwp_total': gwp_total,
        'gwp_unit': gwp_unit,
        'mfr': mfr_value,
        'mfr_unit': mfr_unit,
        'norm_version': None,
        'data_source': None,
        'source_url': None,
        'quality_flag': None,
        'imported_at': None
    }


def display_environmental_data(indicators: List[Dict[str, Any]], exchanges: List[Dict[str, Any]] = None, mfr_candidates: List[Dict[str, Any]] = None):
    """Display environmental data in a readable format"""
    print("\n" + "="*70)
    print("ENVIRONMENTAL IMPACT INDICATORS")
    print("="*70)
    
    if not indicators:
        print("⚠️  No environmental indicators found in this EPD")
        print("   This might be a product flow (Flow) rather than an EPD (Process)")
        print("   Try searching for processes instead of flows")
        return
    
    # Common indicators we're looking for
    important_indicators = {
        'GWP': ['Global Warming Potential', 'GWP', 'Treibhauspotential', 'Global warming'],
        'AP': ['Acidification Potential', 'AP', 'Versauerungspotential', 'Acidification'],
        'EP': ['Eutrophication Potential', 'EP', 'Eutrophierungspotential', 'Eutrophication'],
        'PENRE': ['Primary Energy Non-Renewable', 'PENRE', 'Primärenergie nicht erneuerbar'],
        'PERE': ['Primary Energy Renewable', 'PERE', 'Primärenergie erneuerbar'],
    }
    
    found_important = {}
    
    for indicator in indicators:
        name = indicator['name']
        unit = indicator['unit']
        
        # Check if it's an important indicator
        is_important = False
        indicator_key = None
        for key, keywords in important_indicators.items():
            if any(kw.lower() in name.lower() for kw in keywords):
                is_important = True
                indicator_key = key
                break
        
        if is_important:
            found_important[indicator_key] = indicator
        
        # Display all indicators
        print(f"\n📊 {name} [{unit}]")
        
        # Show amounts by module
        if indicator['modules']:
            for module, value in sorted(indicator['modules'].items()):
                if value is not None:
                    print(f"   {module:20s}: {value:>12.4f} {unit}")
        elif indicator['meanAmount'] is not None:
            print(f"   Mean Value: {indicator['meanAmount']} {unit}")
    
    # Display MFR data if available
    if mfr_candidates:
        print("\n" + "="*70)
        print("MATERIALS FOR RECYCLING (MFR) - CANDIDATES")
        print("="*70)
        
        for idx, mfr_candidate in enumerate(mfr_candidates, 1):
            mfr_name = mfr_candidate.get('name', 'Materials for recycling (MFR)')
            mfr_unit = mfr_candidate.get('unit', 'kg')
            match_conf = mfr_candidate.get('match_confidence', 'unknown')
            print(f"\n♻️  Candidate {idx}: {mfr_name} [{mfr_unit}] (match: {match_conf})")
            
            if mfr_candidate.get('modules'):
                for module, value in sorted(mfr_candidate['modules'].items()):
                    if value is not None:
                        print(f"   {module:20s}: {value:>12.4f} {mfr_unit}")
            elif mfr_candidate.get('meanAmount') is not None:
                print(f"   Mean Value: {mfr_candidate['meanAmount']} {mfr_unit}")
        
        # Show selected best candidate
        best_mfr = select_best_mfr_candidate(mfr_candidates)
        if best_mfr:
            mfr_value, mfr_unit = extract_mfr_value_cradle_to_gate(best_mfr)
            if mfr_value is not None:
                print(f"\n✅ Selected MFR value (cradle-to-gate): {mfr_value:.4f} {mfr_unit}")
    
    # Summary of important indicators
    if found_important:
        print("\n" + "="*70)
        print("KEY ENVIRONMENTAL INDICATORS SUMMARY")
        print("="*70)
        
        # GWP
        if 'GWP' in found_important:
            gwp = found_important['GWP']
            print(f"\n🌍 Global Warming Potential (GWP):")
            if gwp['modules']:
                # Look for A1-A3 (cradle to gate)
                for module in ['A1-A3', 'A1', 'A2', 'A3']:
                    for mod_key, value in gwp['modules'].items():
                        if module in mod_key and value is not None:
                            print(f"   {mod_key}: {value:.4f} {gwp['unit']}")
                            break
        
        # Primary Energy
        for key in ['PENRE', 'PERE']:
            if key in found_important:
                pe = found_important[key]
                label = "Primary Energy Non-Renewable" if key == 'PENRE' else "Primary Energy Renewable"
                print(f"\n⚡ {label}:")
                if pe['modules']:
                    for mod_key, value in sorted(pe['modules'].items()):
                        if value is not None and 'A1-A3' in mod_key:
                            print(f"   {mod_key}: {value:.4f} {pe['unit']}")
        
        # MFR summary
        if mfr_candidates:
            best_mfr = select_best_mfr_candidate(mfr_candidates)
            if best_mfr:
                mfr_value, mfr_unit = extract_mfr_value_cradle_to_gate(best_mfr)
                if mfr_value is not None:
                    print(f"\n♻️  Materials for Recycling (MFR) - Cradle-to-gate:")
                    print(f"   A1-A3: {mfr_value:.4f} {mfr_unit}")


def get_epd_data(client: EPDApiClient, epd_uuid: str) -> Dict[str, Any]:
    """Get full EPD data (processes, not flows)"""
    print(f"📥 Fetching EPD data for UUID: {epd_uuid}")
    # EPDs are processes, so we need to use the processes endpoint
    import requests
    url = f"{client.base_url}/processes/{epd_uuid}"
    params = {'format': 'JSON', 'view': 'detail'}
    headers = client.headers
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        
        if headers.get('Accept', '').find('json') >= 0 or params.get('format', '').upper() == 'JSON':
            return response.json()
        else:
            return response.text
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching EPD: {e}")
        return {}


def main():
    parser = argparse.ArgumentParser(
        description='Extract environmental impact data (GWP, etc.) from Ökobau.dat EPDs'
    )
    parser.add_argument('product_name', nargs='?', 
                       help='Product name to search for')
    parser.add_argument('--uuid', 
                       help='Product/Flow UUID (to find associated EPD)')
    parser.add_argument('--epd-uuid', 
                       help='Direct EPD/Process UUID')
    parser.add_argument('--format', choices=['json', 'table'], default='table',
                       help='Output format (default: table)')
    parser.add_argument('--show-exchanges', action='store_true',
                       help='Also show resource exchanges')
    parser.add_argument('--export-db', action='store_true',
                       help='Export in database-ready JSON format')
    parser.add_argument('--export-csv', 
                       help='Export to CSV file (provide filename)')
    parser.add_argument('--material-id',
                       help='Material ID for database row')
    parser.add_argument('--show-all-mfr', action='store_true',
                       help='Display all MFR candidates in console output')
    
    args = parser.parse_args()
    
    base_url = "https://www.oekobaudat.de/OEKOBAU.DAT/resource"
    client = EPDApiClient(base_url)
    
    epd_uuid = None
    
    # Determine EPD UUID
    if args.epd_uuid:
        epd_uuid = args.epd_uuid
    elif args.uuid:
        # Get product details to find associated EPD
        print(f"📦 Getting product details for UUID: {args.uuid}")
        product_data = client.get_flow_details(args.uuid, format='json', view='detail')
        # Try to find process reference (this might not be direct)
        # For now, search by product name
        print("⚠️  Searching for EPD by product name...")
        if args.product_name:
            epd_uuid = get_epd_for_product(client, args.product_name)
    elif args.product_name:
        epd_uuid = get_epd_for_product(client, args.product_name)
    else:
        parser.print_help()
        return
    
    if not epd_uuid:
        print("❌ Could not find EPD UUID. Try:")
        print("   1. Search for processes directly: python get_environmental_data.py 'Product Name'")
        print("   2. Use --epd-uuid with a known process UUID")
        return
    
    print(f"✅ Found EPD UUID: {epd_uuid}")
    
    # Get EPD data
    epd_data = get_epd_data(client, epd_uuid)
    
    if not epd_data:
        print("❌ Could not retrieve EPD data")
        return
    
    # Extract environmental indicators
    indicators = extract_environmental_indicators(epd_data)
    
    # Extract MFR candidates (all matches)
    mfr_candidates = extract_mfr_data(epd_data)
    
    # Extract exchanges if requested
    exchanges = None
    if args.show_exchanges:
        exchanges = extract_exchanges(epd_data)
    
    # Prepare database row if requested
    if args.export_db or args.export_csv:
        db_row = prepare_db_row(indicators, mfr_candidates, epd_uuid, 
                               material_id=args.material_id, mat_name=args.product_name)
        
        if args.export_db:
            print(json.dumps(db_row, indent=2))
            return
        
        if args.export_csv:
            import csv
            # Write CSV with database column names
            fieldnames = ['obd_uuid', 'material_id', 'mat_name', 'gwp_total', 'gwp_unit', 
                         'mfr', 'mfr_unit', 'norm_version', 'data_source', 'source_url', 
                         'quality_flag', 'imported_at']
            with open(args.export_csv, 'w', newline='') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerow(db_row)
            print(f"✅ Exported database row to {args.export_csv}")
            return
    
    # Display results
    if args.format == 'json':
        output = {'indicators': indicators}
        if mfr_candidates:
            output['mfr_candidates'] = mfr_candidates
            output['best_mfr'] = select_best_mfr_candidate(mfr_candidates)
        if exchanges:
            output['exchanges'] = exchanges
        print(json.dumps(output, indent=2))
    else:
        # Show all MFR candidates if requested, otherwise show summary
        display_environmental_data(indicators, exchanges, mfr_candidates if args.show_all_mfr else [])
        
        if exchanges and args.show_exchanges:
            print("\n" + "="*70)
            print("RESOURCE EXCHANGES")
            print("="*70)
            for exc in exchanges[:10]:  # Show first 10
                print(f"\n{exc['name']} ({exc['direction']})")
                if exc['modules']:
                    for module, value in exc['modules'].items():
                        if value is not None:
                            print(f"   {module}: {value}")
    
    print("\n" + "="*70)
    print(f"💡 Tip: Use --epd-uuid {epd_uuid} to get this data directly next time")
    print("="*70)


if __name__ == '__main__':
    main()

