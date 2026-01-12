#!/usr/bin/env python3
"""Test script for the crawler endpoint"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test root endpoint"""
    print("Testing health endpoint...")
    resp = requests.get(f"{BASE_URL}/")
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.json()}\n")
    return resp.status_code == 200

def test_scan(target="http://example.com"):
    """Test scan endpoint"""
    print(f"Testing scan endpoint with target: {target}...")
    resp = requests.post(
        f"{BASE_URL}/scan",
        json={"target": target}
    )
    print(f"Status: {resp.status_code}")
    data = resp.json()
    if 'error' in data:
        print(f"Error: {data['error']}")
    print(f"Total discovered: {data.get('total_discovered', 0)}")
    print(f"DB enabled: {data.get('db_enabled', False)}")
    print(f"Sample endpoints:")
    for ep in data.get('endpoints', [])[:3]:
        print(f"  {ep.get('method')} {ep.get('url')}")
    return resp.status_code == 200

if __name__ == "__main__":
    print("=" * 50)
    print("StateVault Prober - Backend Test")
    print("=" * 50 + "\n")
    
    if test_health():
        print("✓ Health check passed\n")
        # Test with a simple target
        if test_scan():
            print("\n✓ Scan test passed")
        else:
            print("\n✗ Scan test failed")
    else:
        print("✗ Health check failed - is backend running?")
