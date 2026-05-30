import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from app.services.diff_parser import ParsedChunk

load_dotenv()

# Configure Gemini with your API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# This defines what one code issue looks like
# Example: {"file": "app.py", "line": 10, "severity": "warning", ...}
ISSUE_SCHEMA = """
{
    "file": "filename.py",
    "line": 42,
    "severity": "critical | warning | info",
    "category": "security | performance | style | bug | maintainability",
    "message": "Short description of the issue",
    "suggestion": "How to fix it"
}
"""

# The system prompt — instructions we give the AI
def build_system_prompt(language: str) -> str:
    language_rules = {
        "python"    : "Check for PEP8 style, type hints, exception handling, security issues.",
        "javascript": "Check for var vs let/const, async/await, null checks, XSS vulnerabilities.",
        "typescript": "Check for proper typing, null safety, interface usage.",
        "java"      : "Check for null pointer risks, proper exception handling, SOLID principles.",
        "go"        : "Check for error handling, goroutine safety, proper defer usage.",
    }

    rules = language_rules.get(language, "Check for general code quality, bugs, and security issues.")

    return f"""You are an expert code reviewer. Review the provided code diff carefully.

Language: {language}
Rules: {rules}

You MUST respond with ONLY a valid JSON array of issues found.
No explanation, no markdown, no extra text — ONLY the JSON array.

Each issue must follow this exact format:
{ISSUE_SCHEMA}

Severity levels:
- critical: bugs, security vulnerabilities, data loss risks
- warning: performance issues, bad practices, maintainability
- info: style suggestions, minor improvements

If no issues found, return an empty array: []
"""


# Main function — sends code to AI and gets review back
async def review_code_chunk(chunk: ParsedChunk) -> list[dict]:
    try:
        model = genai.GenerativeModel(
            model_name         = "gemini-3.5-flash",
            system_instruction = build_system_prompt(chunk.language)
        )

        # Build the message to send to AI
        user_message = f"""Please review this {chunk.language} code diff:

File: {chunk.file_path}

Changes:
{chunk.context}

Return ONLY a JSON array of issues found.
"""

        # Send to Gemini
        response = model.generate_content(
            contents          = user_message,
            generation_config = genai.GenerationConfig(
                temperature      = 0.1,
                max_output_tokens= 2048,
            )
        )

        # Get the response text
        raw = response.text.strip()

        # Clean up response (remove markdown if AI added it)
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        # Parse JSON response
        issues = json.loads(raw)

        # Make sure it's a list
        if not isinstance(issues, list):
            issues = []

        print(f"✅ AI found {len(issues)} issues in {chunk.file_path}")
        return issues

    except json.JSONDecodeError:
        print(f"⚠️ AI response was not valid JSON for {chunk.file_path}")
        return []
    except Exception as e:
        print(f"❌ Error calling Gemini API: {e}")
        return []


# Calculate overall score based on issues found
def calculate_score(issues: list[dict]) -> int:
    if not issues:
        return 100  # perfect score!

    deductions = {
        "critical": 15,
        "warning" :  5,
        "info"    :  2
    }

    score = 100
    for issue in issues:
        severity = issue.get("severity", "info")
        score   -= deductions.get(severity, 2)

    # Score can't go below 0
    return max(0, score)