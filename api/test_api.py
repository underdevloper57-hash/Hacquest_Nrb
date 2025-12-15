"""
Test script to verify backend functionality
Run this after starting the backend server
"""
import requests
import json
from datetime import datetime

API_BASE = "http://localhost:8000"

def test_endpoint(endpoint, params=None):
    """Test an API endpoint"""
    try:
        url = f"{API_BASE}{endpoint}"
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            print(f"✅ {endpoint}")
            data = response.json()
            
            # Show sample data
            if endpoint == "/":
                print(f"   App: {data.get('app')}")
            elif endpoint == "/traffic":
                print(f"   Locations: {len(data.get('locations', []))}")
                if data.get('locations'):
                    first = data['locations'][0]
                    print(f"   Sample: {first['name']} - Stress: {first['traffic_stress']}")
            elif endpoint == "/weather":
                print(f"   Weather: {data.get('weather')}")
                print(f"   Rain: {data.get('rain_intensity')}mm")
                print(f"   Multiplier: {data.get('rain_multiplier')}x")
            elif endpoint == "/water":
                print(f"   Mode: {data.get('mode')}")
                print(f"   Locations: {len(data.get('locations', []))}")
            elif endpoint == "/waste":
                print(f"   Mode: {data.get('mode')}")
                print(f"   Locations: {len(data.get('locations', []))}")
            elif endpoint == "/bottlenecks":
                print(f"   Mode: {data.get('mode')}")
                print(f"   Top Bottlenecks:")
                for i, b in enumerate(data.get('top_bottlenecks', [])[:3], 1):
                    print(f"     {i}. {b['name']} - Stress: {b['total_stress']}")
            
            print()
            return True
        else:
            print(f"❌ {endpoint} - Status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ {endpoint} - Connection refused. Is the backend running?")
        return False
    except Exception as e:
        print(f"❌ {endpoint} - Error: {e}")
        return False

def main():
    print("="*60)
    print("🏙️  Bangalore Bottleneck Finder - Backend Test")
    print("="*60)
    print(f"Testing API at: {API_BASE}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    print()
    
    tests = [
        ("/", None),
        ("/traffic", None),
        ("/weather", None),
        ("/water", {"mode": "normal"}),
        ("/water", {"mode": "rain"}),
        ("/waste", {"mode": "normal"}),
        ("/waste", {"mode": "peak"}),
        ("/bottlenecks", {"mode": "normal"}),
        ("/bottlenecks", {"mode": "rain"}),
        ("/bottlenecks", {"mode": "peak"}),
    ]
    
    passed = 0
    failed = 0
    
    for endpoint, params in tests:
        param_str = f"?{params}" if params else ""
        print(f"Testing: {endpoint}{param_str}")
        if test_endpoint(endpoint, params):
            passed += 1
        else:
            failed += 1
    
    print("="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60)
    
    if failed == 0:
        print("✅ All tests passed! Backend is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    print()
    print("Next steps:")
    print("1. If tests passed, start the frontend: cd frontend && npm run dev")
    print("2. Open http://localhost:3000 in your browser")
    print("3. Try different stress modes and filters")

if __name__ == "__main__":
    main()
