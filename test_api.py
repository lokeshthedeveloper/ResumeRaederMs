#!/usr/bin/env python3
"""
Simple test script to verify CV Parser API is working
Usage: python test_api.py <path_to_cv_file>
"""

import sys
import requests
import json


def test_parse_cv(file_path: str, base_url: str = "http://localhost:8000"):
    """Test the /parse-cv endpoint"""

    print(f"\n{'='*60}")
    print("CV Parser API Test")
    print(f"{'='*60}\n")

    # Test health endpoint
    print("1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("   ✓ Health check passed")
        else:
            print(f"   ✗ Health check failed: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print(f"   ✗ Could not connect to {base_url}")
        print("   Make sure the service is running: uvicorn app.main:app --reload")
        return

    # Test parse-cv endpoint
    print(f"\n2. Testing CV parsing with file: {file_path}")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{base_url}/parse-cv", files=files)

        if response.status_code == 200:
            print("   ✓ CV parsed successfully\n")
            data = response.json()

            print(f"{'='*60}")
            print("PARSED RESULTS")
            print(f"{'='*60}\n")

            print(f"File Type: {data['file_type']}")
            print(f"File Size: {data['file_size']} bytes")
            print(f"\nName: {data['parsed_data']['name']}")
            print(f"Email: {data['parsed_data']['email']}")
            print(f"Phone: {data['parsed_data']['phone']}")

            print(f"\nSkills ({len(data['parsed_data']['skills'])}):")
            for skill in data['parsed_data']['skills']:
                print(f"  - {skill}")

            print(f"\nExperience ({len(data['parsed_data']['experience'])}):")
            for exp in data['parsed_data']['experience']:
                print(f"  - {exp[:100]}...")  # Truncate long entries

            print(f"\nEducation ({len(data['parsed_data']['education'])}):")
            for edu in data['parsed_data']['education']:
                print(f"  - {edu[:100]}...")

            print(f"\nRaw Text Preview (first 200 chars):")
            print(f"{data['raw_text'][:200]}...\n")

            print(f"{'='*60}")
            print("Full JSON Response:")
            print(f"{'='*60}")
            print(json.dumps(data, indent=2))

        else:
            print(f"   ✗ Parsing failed: {response.status_code}")
            print(f"   Error: {response.json()}")

    except FileNotFoundError:
        print(f"   ✗ File not found: {file_path}")
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <path_to_cv_file>")
        print("\nExample:")
        print("  python test_api.py sample_resume.pdf")
        sys.exit(1)

    file_path = sys.argv[1]
    base_url = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8000"

    test_parse_cv(file_path, base_url)
