import re
import logging
from typing import List, Optional
from app.models import ParsedData

logger = logging.getLogger(__name__)


class CVParser:
    """Parse extracted text into structured data using pyresparser"""

    # Common skill keywords (fallback for manual parsing)
    SKILL_KEYWORDS = [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin',
        'go', 'rust', 'scala', 'r', 'matlab', 'sql', 'nosql', 'mongodb', 'postgresql', 'mysql',
        'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring', 'laravel',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'jenkins', 'git', 'ci/cd', 'devops',
        'machine learning', 'deep learning', 'ai', 'data science', 'tensorflow', 'pytorch',
        'api', 'rest', 'graphql', 'microservices', 'agile', 'scrum', 'html', 'css', 'sass',
        'webpack', 'babel', 'redux', 'fastapi', 'pandas', 'numpy', 'scikit-learn', 'selenium',
        'junit', 'pytest', 'jest', 'linux', 'unix', 'bash', 'powershell', 'tableau', 'power bi'
    ]

    @staticmethod
    def extract_email(text: str) -> Optional[str]:
        """
        Extract email address from text

        Args:
            text: Text to search

        Returns:
            Email address or None
        """
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None

    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        """
        Extract phone number from text

        Args:
            text: Text to search

        Returns:
            Phone number or None
        """
        # Pattern for various phone formats
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # +1-555-123-4567
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # (555) 123-4567
            r'\+?\d{10,}',  # +15551234567
        ]

        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]

        return None

    @staticmethod
    def extract_name(text: str) -> Optional[str]:
        """
        Extract name from text (simple heuristic - first non-empty line)

        Args:
            text: Text to search

        Returns:
            Name or None
        """
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            # Skip empty lines, emails, phone numbers
            if not line or '@' in line or re.search(r'\d{3,}', line):
                continue
            # Check if line looks like a name (2-4 words, mostly letters)
            words = line.split()
            if 1 <= len(words) <= 4 and all(word.replace('.', '').isalpha() for word in words):
                return line
        return None

    @staticmethod
    def extract_skills(text: str) -> List[str]:
        """
        Extract skills from text

        Args:
            text: Text to search

        Returns:
            List of skills
        """
        text_lower = text.lower()
        found_skills = []

        for skill in CVParser.SKILL_KEYWORDS:
            # Use word boundary for better matching
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                # Capitalize first letter of each word
                formatted_skill = ' '.join(word.capitalize() for word in skill.split())
                if formatted_skill not in found_skills:
                    found_skills.append(formatted_skill)

        return found_skills

    @staticmethod
    def extract_experience(text: str) -> List[str]:
        """
        Extract work experience entries from text

        Args:
            text: Text to search

        Returns:
            List of experience entries
        """
        experience_entries = []

        # Keywords that indicate experience section
        experience_keywords = ['experience', 'employment', 'work history', 'professional experience']

        # Find the experience section
        text_lower = text.lower()
        lines = text.split('\n')

        in_experience_section = False
        current_entry = []

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check if we're entering experience section
            if any(keyword in line_lower for keyword in experience_keywords):
                in_experience_section = True
                continue

            # Check if we're leaving experience section (entering education, skills, etc.)
            if in_experience_section and any(keyword in line_lower for keyword in ['education', 'skills', 'certifications', 'projects']):
                in_experience_section = False
                break

            if in_experience_section and line.strip():
                # Look for patterns that indicate job entries (with dates)
                # Pattern: year ranges like 2019-2023, 2019-Present, etc.
                if re.search(r'\b(19|20)\d{2}\s*[-–—]\s*((19|20)\d{2}|present|current)\b', line_lower):
                    if current_entry:
                        experience_entries.append(' '.join(current_entry))
                    current_entry = [line.strip()]
                elif current_entry:
                    # Add to current entry if it's a continuation
                    if len(line.strip()) > 10:  # Avoid adding very short lines
                        current_entry.append(line.strip())
                elif len(line.strip()) > 15:  # Start new entry if line is substantial
                    current_entry = [line.strip()]

        # Add the last entry
        if current_entry:
            experience_entries.append(' '.join(current_entry))

        # Limit each entry to reasonable length
        experience_entries = [entry[:200] for entry in experience_entries if len(entry) > 10]

        return experience_entries[:10]  # Return max 10 entries

    @staticmethod
    def extract_education(text: str) -> List[str]:
        """
        Extract education entries from text

        Args:
            text: Text to search

        Returns:
            List of education entries
        """
        education_entries = []

        # Keywords that indicate education section
        education_keywords = ['education', 'academic', 'qualification']

        # Degree keywords
        degree_keywords = ['b.tech', 'b.e.', 'b.sc', 'm.tech', 'm.e.', 'm.sc', 'phd', 'mba',
                          'bachelor', 'master', 'diploma', 'associate', 'doctorate']

        lines = text.split('\n')
        text_lower = text.lower()

        in_education_section = False
        current_entry = []

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check if we're entering education section
            if any(keyword in line_lower for keyword in education_keywords):
                in_education_section = True
                continue

            # Check if we're leaving education section
            if in_education_section and any(keyword in line_lower for keyword in ['experience', 'skills', 'certifications', 'projects']):
                in_education_section = False
                break

            if in_education_section and line.strip():
                # Look for degree patterns or year patterns
                has_degree = any(degree in line_lower for degree in degree_keywords)
                has_year = re.search(r'\b(19|20)\d{2}\b', line)

                if has_degree or has_year:
                    if current_entry:
                        education_entries.append(' '.join(current_entry))
                    current_entry = [line.strip()]
                elif current_entry and len(line.strip()) > 5:
                    current_entry.append(line.strip())

        # Add the last entry
        if current_entry:
            education_entries.append(' '.join(current_entry))

        # Also search for degree patterns anywhere in text if education section wasn't found
        if not education_entries:
            for line in lines:
                line_lower = line.lower()
                if any(degree in line_lower for degree in degree_keywords):
                    education_entries.append(line.strip())

        # Limit each entry to reasonable length
        education_entries = [entry[:200] for entry in education_entries if len(entry) > 5]

        return education_entries[:5]  # Return max 5 entries

    @staticmethod
    def extract_sections(text: str) -> dict:
        """
        Extract all sections from CV dynamically based on headings

        Args:
            text: Raw CV text

        Returns:
            Dictionary with section headings as keys and content as values
        """
        sections = {}
        lines = text.split('\n')

        current_section = None
        current_content = []

        # Common section heading patterns
        section_patterns = [
            r'^[A-Z\s&/]{3,}$',  # All caps (e.g., "WORK EXPERIENCE")
            r'^[A-Z][A-Za-z\s&/]+:$',  # Capitalized with colon (e.g., "Professional Summary:")
        ]

        for i, line in enumerate(lines):
            line_stripped = line.strip()

            # Skip empty lines at the beginning
            if not line_stripped:
                if current_section and current_content:
                    current_content.append('')  # Preserve spacing within sections
                continue

            # Check if this line is a section heading
            is_heading = False
            for pattern in section_patterns:
                if re.match(pattern, line_stripped):
                    # Additional validation: heading should be relatively short
                    if len(line_stripped) < 50 and not re.search(r'\d{4}', line_stripped):
                        is_heading = True
                        break

            if is_heading:
                # Save previous section
                if current_section:
                    content_text = '\n'.join(current_content).strip()
                    if content_text:
                        sections[current_section] = content_text

                # Start new section
                current_section = line_stripped.rstrip(':').strip()
                current_content = []
            else:
                # Add to current section content
                if current_section:
                    current_content.append(line_stripped)

        # Save the last section
        if current_section and current_content:
            content_text = '\n'.join(current_content).strip()
            if content_text:
                sections[current_section] = content_text

        return sections

    @staticmethod
    def parse(raw_text: str, file_path: Optional[str] = None) -> ParsedData:
        """
        Parse resume with dynamic section extraction

        Args:
            raw_text: Raw extracted text
            file_path: Path to the resume file (optional, for future use)

        Returns:
            ParsedData object with extracted contact info and dynamic sections
        """
        logger.info("Parsing resume with dynamic section extraction")

        # Extract basic contact information
        name = CVParser.extract_name(raw_text)
        email = CVParser.extract_email(raw_text)
        phone = CVParser.extract_phone(raw_text)

        # Extract all sections dynamically
        sections = CVParser.extract_sections(raw_text)

        # Remove the name from sections if it appears as a heading
        if name and name in sections:
            del sections[name]

        logger.info(f"Extracted {len(sections)} sections from resume")

        return ParsedData(
            name=name,
            email=email,
            phone=phone,
            sections=sections
        )
