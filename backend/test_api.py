#!/usr/bin/env python3
"""
TCPA Compliance API - Test Script

This script tests all API endpoints and functionality.
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
API_KEY = "demo_key_123"
HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json"
}

def test_health_check():
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Health check passed: {result['status']}")
            print(f"   Supported states: {result['supported_states']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_compliance_check():
    """Test compliance check endpoint"""
    print("\n🔍 Testing compliance check...")
    
    test_cases = [
        {
            "name": "New York, NY",
            "phone": "2125551234",
            "zip": "10001",
            "area": "212"
        },
        {
            "name": "Los Angeles, CA", 
            "phone": "3105555678",
            "zip": "90210",
            "area": "310"
        },
        {
            "name": "Chicago, IL",
            "phone": "3125559012", 
            "zip": "60601",
            "area": "312"
        },
        {
            "name": "Houston, TX",
            "phone": "7135553456",
            "zip": "77001", 
            "area": "713"
        }
    ]
    
    for case in test_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/api/v1/check-compliance",
                headers=HEADERS,
                json={
                    "phone_number": case["phone"],
                    "zip_code": case["zip"],
                    "area_code": case["area"]
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {case['name']}: {result['status']} - {result['message']}")
                print(f"   Timezone: {result['timezone']}, State: {result['state']}")
            else:
                print(f"❌ {case['name']}: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ {case['name']}: Error - {e}")

def test_validation_errors():
    """Test validation error handling"""
    print("\n🔍 Testing validation errors...")
    
    error_cases = [
        {
            "name": "Invalid phone number",
            "data": {"phone_number": "123", "zip_code": "10001", "area_code": "212"}
        },
        {
            "name": "Invalid ZIP code", 
            "data": {"phone_number": "2125551234", "zip_code": "123", "area_code": "212"}
        },
        {
            "name": "Invalid area code",
            "data": {"phone_number": "2125551234", "zip_code": "10001", "area_code": "12"}
        }
    ]
    
    for case in error_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/api/v1/check-compliance",
                headers=HEADERS,
                json=case["data"]
            )
            
            if response.status_code == 400:
                result = response.json()
                print(f"✅ {case['name']}: Properly rejected - {result.get('message', 'No message')}")
            else:
                print(f"❌ {case['name']}: Should have been rejected but got {response.status_code}")
                
        except Exception as e:
            print(f"❌ {case['name']}: Error - {e}")

def test_authentication():
    """Test authentication"""
    print("\n🔍 Testing authentication...")
    
    # Test without API key
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/check-compliance",
            headers={"Content-Type": "application/json"},
            json={"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}
        )
        
        if response.status_code == 401:
            print("✅ No API key: Properly rejected")
        else:
            print(f"❌ No API key: Should have been rejected but got {response.status_code}")
            
    except Exception as e:
        print(f"❌ No API key: Error - {e}")
    
    # Test with invalid API key
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/check-compliance",
            headers={"X-API-Key": "invalid_key", "Content-Type": "application/json"},
            json={"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}
        )
        
        if response.status_code == 401:
            print("✅ Invalid API key: Properly rejected")
        else:
            print(f"❌ Invalid API key: Should have been rejected but got {response.status_code}")
            
    except Exception as e:
        print(f"❌ Invalid API key: Error - {e}")

def test_usage_stats():
    """Test usage statistics"""
    print("\n🔍 Testing usage statistics...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/usage-stats", headers=HEADERS)
        
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Usage stats: Total requests: {stats['total_requests']}")
            print(f"   Requests today: {stats['requests_today']}")
            print(f"   Requests this hour: {stats['requests_this_hour']}")
            print(f"   Average per minute: {stats['average_requests_per_minute']:.2f}")
        else:
            print(f"❌ Usage stats failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Usage stats error: {e}")

def test_supported_states():
    """Test supported states endpoint"""
    print("\n🔍 Testing supported states...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/supported-states")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Supported states: {result['count']} states")
            print(f"   Sample states: {', '.join(result['supported_states'][:5])}...")
        else:
            print(f"❌ Supported states failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Supported states error: {e}")

def test_area_code_validation():
    """Test area code validation"""
    print("\n🔍 Testing area code validation...")
    
    test_area_codes = ["212", "310", "312", "999"]  # 999 should be invalid
    
    for area_code in test_area_codes:
        try:
            response = requests.post(
                f"{BASE_URL}/api/v1/validate-area-code",
                headers=HEADERS,
                params={"area_code": area_code}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result["is_valid"]:
                    print(f"✅ Area code {area_code}: Valid - {result.get('state', 'Unknown state')}")
                else:
                    print(f"✅ Area code {area_code}: Invalid (as expected)")
            else:
                print(f"❌ Area code {area_code}: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Area code {area_code}: Error - {e}")

def test_rate_limiting():
    """Test rate limiting (basic test)"""
    print("\n🔍 Testing rate limiting...")
    
    # Make several rapid requests
    success_count = 0
    rate_limited = False
    
    for i in range(10):
        try:
            response = requests.post(
                f"{BASE_URL}/api/v1/check-compliance",
                headers=HEADERS,
                json={"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}
            )
            
            if response.status_code == 200:
                success_count += 1
            elif response.status_code == 429:
                rate_limited = True
                print(f"✅ Rate limiting: Hit limit after {i+1} requests")
                break
                
        except Exception as e:
            print(f"❌ Rate limiting test error: {e}")
            break
    
    if not rate_limited:
        print(f"✅ Rate limiting: Made {success_count} requests without hitting limit")
    
    # Check rate limit headers
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/check-compliance",
            headers=HEADERS,
            json={"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}
        )
        
        if response.status_code == 200:
            headers = response.headers
            if "X-RateLimit-Limit" in headers:
                print(f"✅ Rate limit headers present:")
                print(f"   Limit: {headers.get('X-RateLimit-Limit')}")
                print(f"   Remaining: {headers.get('X-RateLimit-Remaining')}")
            else:
                print("⚠️  Rate limit headers not found")
                
    except Exception as e:
        print(f"❌ Rate limit headers test error: {e}")

def main():
    """Run all tests"""
    print("🎯 TCPA Compliance API - Test Suite")
    print("=" * 50)
    print(f"Testing API at: {BASE_URL}")
    print(f"Using API key: {API_KEY}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not responding correctly")
            print("Please start the server with: python run.py")
            return
    except Exception as e:
        print("❌ Cannot connect to server")
        print("Please start the server with: python run.py")
        print(f"Error: {e}")
        return
    
    # Run tests
    test_health_check()
    test_compliance_check()
    test_validation_errors()
    test_authentication()
    test_usage_stats()
    test_supported_states()
    test_area_code_validation()
    test_rate_limiting()
    
    print("\n" + "=" * 50)
    print("🎉 Test suite completed!")
    print("\n📚 Next steps:")
    print("1. Open API docs: http://localhost:8000/docs")
    print("2. Start dashboard: python run.py --dashboard")
    print("3. Test with the Streamlit interface")
    print("4. Check API_USAGE_GUIDE.md for more examples")

if __name__ == "__main__":
    main()
