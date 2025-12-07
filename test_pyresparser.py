#!/usr/bin/env python3
"""
Quick test script to verify pyresparser integration
"""
import sys
import os

# Add app to path
sys.path.insert(0, os.path.dirname(__file__))

from app.services.parser import CVParser
from app.services.extractor import TextExtractor

def test_resume_parsing():
    """Test parsing with sample resume"""
    # Path to sample resume
    resume_path = "./sample_resume.txt"

    if not os.path.exists(resume_path):
        print(f"Error: {resume_path} not found")
        return

    print(f"Testing resume parsing with: {resume_path}\n")
    print("=" * 80)

    try:
        # Extract text
        print("\n1. Extracting text...")
        raw_text = TextExtractor.extract_text(resume_path, "txt")
        print(f"   ✓ Extracted {len(raw_text)} characters")

        # Parse with pyresparser
        print("\n2. Parsing with pyresparser...")
        parsed_data = CVParser.parse(raw_text, file_path=resume_path)
        print(f"   ✓ Parsing completed")

        # Display results
        print("\n3. Parsed Results:")
        print("=" * 80)
        print(f"\n📋 Name: {parsed_data.name}")
        print(f"📧 Email: {parsed_data.email}")
        print(f"📱 Phone: {parsed_data.phone}")
        print(f"📱 Mobile: {parsed_data.mobile_number}")

        print(f"\n💼 Skills ({len(parsed_data.skills)}):")
        for skill in parsed_data.skills[:10]:  # Show first 10
            print(f"   • {skill}")
        if len(parsed_data.skills) > 10:
            print(f"   ... and {len(parsed_data.skills) - 10} more")

        print(f"\n🏢 Companies ({len(parsed_data.company_names)}):")
        for company in parsed_data.company_names:
            print(f"   • {company}")

        print(f"\n🎓 Education ({len(parsed_data.education)}):")
        for edu in parsed_data.education:
            print(f"   • {edu}")

        print(f"\n🎓 Colleges ({len(parsed_data.college_name)}):")
        for college in parsed_data.college_name:
            print(f"   • {college}")

        print(f"\n🎓 Degrees ({len(parsed_data.degree)}):")
        for degree in parsed_data.degree:
            print(f"   • {degree}")

        print(f"\n💼 Designations ({len(parsed_data.designation)}):")
        for designation in parsed_data.designation:
            print(f"   • {designation}")

        print(f"\n⏱️  Total Experience: {parsed_data.total_experience} years")
        print(f"📄 Number of Pages: {parsed_data.no_of_pages}")

        print("\n" + "=" * 80)
        print("✅ Test completed successfully!")

    except Exception as e:
        print(f"\n❌ Error during parsing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_resume_parsing()
