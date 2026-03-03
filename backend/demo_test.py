#!/usr/bin/env python3
"""
TCPA Compliance API - Demo Test

This script demonstrates the core functionality without requiring the full server.
"""

from app.services.compliance import get_compliance_service
from app.services.quiet_hours import get_quiet_hours_service
from app.services.timezone import get_timezone_service
import json
from datetime import datetime

def demo_compliance_system():
    """Demonstrate the TCPA compliance system"""
    print("🎯 TCPA Compliance API - Demo Test")
    print("=" * 50)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Initialize services
    print("🔧 Initializing services...")
    quiet_hours_service = get_quiet_hours_service()
    timezone_service = get_timezone_service()
    compliance_service = get_compliance_service()
    
    print(f"✅ Quiet Hours Service: {len(quiet_hours_service.get_all_states())} states loaded")
    print(f"✅ Timezone Service: {len(timezone_service.zip_to_timezone)} ZIP codes mapped")
    print()
    
    # Test cases
    test_cases = [
        {
            "name": "New York, NY (Business Hours)",
            "phone": "2125551234",
            "zip": "10001",
            "area": "212"
        },
        {
            "name": "Los Angeles, CA (Different Timezone)",
            "phone": "3105555678",
            "zip": "90210",
            "area": "310"
        },
        {
            "name": "Chicago, IL (Central Time)",
            "phone": "3125559012",
            "zip": "60601",
            "area": "312"
        },
        {
            "name": "Houston, TX (Central Time)",
            "phone": "7135553456",
            "zip": "77001",
            "area": "713"
        },
        {
            "name": "Miami, FL (Eastern Time)",
            "phone": "3055557890",
            "zip": "33101",
            "area": "305"
        },
        {
            "name": "Seattle, WA (Pacific Time)",
            "phone": "2065552345",
            "zip": "98101",
            "area": "206"
        }
    ]
    
    print("🧪 Running Compliance Checks:")
    print("-" * 50)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{i}. {case['name']}")
        print(f"   Phone: {case['phone']}, ZIP: {case['zip']}, Area: {case['area']}")
        
        try:
            result = compliance_service.check_compliance(
                case['phone'], case['zip'], case['area']
            )
            
            # Status indicator
            status_icon = "✅" if result.status.value == "allowed" else "⚠️" if result.status.value == "quiet_hours" else "❌"
            
            print(f"   {status_icon} Status: {result.status.value}")
            print(f"   📢 Recommendation: {result.recommendation.value}")
            print(f"   🕐 Current Time: {result.current_local_time.strftime('%H:%M %Z')}")
            print(f"   🌍 Timezone: {result.timezone}")
            print(f"   🗺️  State: {result.state}")
            print(f"   💬 Message: {result.message}")
            
            if result.next_allowed_time:
                print(f"   ⏰ Next allowed: {result.next_allowed_time.strftime('%H:%M %Z')}")
            
            # Show quiet hours info
            quiet_hours = result.quiet_hours
            print(f"   📋 Quiet Hours: {quiet_hours['mon_fri_allowed']} (Mon-Fri)")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("📊 System Statistics:")
    print(f"   Supported States: {len(quiet_hours_service.get_all_states())}")
    print(f"   ZIP Codes Mapped: {len(timezone_service.zip_to_timezone)}")
    print(f"   Area Codes Supported: {len(quiet_hours_service.area_code_to_state)}")
    
    # Show some sample states
    states = sorted(quiet_hours_service.get_all_states())[:10]
    print(f"   Sample States: {', '.join(states)}...")
    
    print("\n🔑 Demo API Keys for Testing:")
    api_keys = [
        ("demo_key_123", "Demo Key", 100),
        ("test_key_456", "Test Key", 50),
        ("beta_key_789", "Beta Key", 200),
        ("prod_key_abc", "Production Key", 1000)
    ]
    
    for key, name, limit in api_keys:
        print(f"   • {key}: {name} ({limit} req/min)")
    
    print("\n🚀 Ready to Start Server!")
    print("   Run: python run.py")
    print("   API Docs: http://localhost:8000/docs")
    print("   Dashboard: http://localhost:8501")
    
    print("\n📚 Example API Call:")
    print('   curl -X POST "http://localhost:8000/api/v1/check-compliance" \\')
    print('     -H "X-API-Key: demo_key_123" \\')
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"phone_number": "2125551234", "zip_code": "10001", "area_code": "212"}\'')

if __name__ == "__main__":
    demo_compliance_system()
