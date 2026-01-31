"""
MarketAI Suite - API Testing Script
Quick verification of all endpoints
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_endpoint(name, endpoint, data):
    """Test a single endpoint"""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(f"{BASE_URL}{endpoint}", json=data)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if not result.get('error'):
                print("✅ SUCCESS")
                # Print first 200 chars of response
                content_key = 'campaign' if 'campaign' in result else 'pitch' if 'pitch' in result else None
                if content_key:
                    print(f"\nPreview: {result[content_key][:200]}...")
                elif 'score' in result:
                    print(f"\nScore: {result['score']}")
                    print(f"Classification: {result['classification']}")
                    print(f"Analysis Preview: {result['analysis'][:200]}...")
            else:
                print(f"❌ ERROR: {result.get('message')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"❌ EXCEPTION: {e}")


def main():
    print("\n" + "="*60)
    print("🚀 MarketAI Suite - API Testing Suite")
    print("="*60)
    
    # Test 1: Campaign Generator
    test_endpoint(
        "Campaign Generator",
        "/campaign",
        {
            "product": "AI-powered email marketing platform for B2B SaaS companies",
            "audience": "Marketing directors at mid-size tech companies (100-500 employees)",
            "platforms": "LinkedIn, Email Marketing"
        }
    )
    
    # Test 2: Pitch Generator
    test_endpoint(
        "Pitch Generator",
        "/pitch",
        {
            "product": "CloudInventory Pro - AI-Powered Supply Chain Management",
            "persona": "VP of Operations at Fortune 500 manufacturing company with $10M inventory"
        }
    )
    
    # Test 3: Lead Scoring
    test_endpoint(
        "Lead Scoring",
        "/lead-scoring",
        {
            "name": "Acme Manufacturing - Sarah Johnson (COO)",
            "budget": "$200,000-$500,000 allocated for Q1 2026, pre-approved by CFO",
            "need": "Critical inventory management issues causing $3M annual losses due to stockouts",
            "urgency": "Critical - Need solution within 30 days"
        }
    )
    
    # Test 4: Validation - Empty Fields
    print(f"\n{'='*60}")
    print("Testing: Input Validation (Empty Fields)")
    print(f"{'='*60}")
    
    response = requests.post(
        f"{BASE_URL}/campaign",
        json={"product": "", "audience": "", "platforms": ""}
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 400:
        print("✅ Validation working correctly")
        print(f"Message: {response.json().get('message')}")
    else:
        print("❌ Validation not working as expected")
    
    print("\n" + "="*60)
    print("✅ Testing Complete!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
