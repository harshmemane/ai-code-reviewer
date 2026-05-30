import asyncio
from app.services.diff_parser import ParsedChunk
from app.services.llm_client import review_code_chunk, calculate_score

# A sample chunk with some intentional bad code
SAMPLE_CHUNK = ParsedChunk(
    file_path     = "app.py",
    language      = "python",
    added_lines   = [{"line_number": 5, "content": "password = '12345'"}],
    removed_lines = [],
    context       = """
+ import os
+ 
+ password = '12345'
+ query = "SELECT * FROM users WHERE id = " + user_input
+ eval(user_input)
"""
)

async def test_ai_review():
    print("🤖 Sending code to Gemini AI for review...")
    print("⏳ This may take 5-10 seconds...\n")

    issues = await review_code_chunk(SAMPLE_CHUNK)

    print(f"\n📋 Issues found: {len(issues)}")
    for issue in issues:
        print(f"\n  🔍 {issue.get('severity', '?').upper()}: {issue.get('message', '?')}")
        print(f"     File: {issue.get('file', '?')} Line: {issue.get('line', '?')}")
        print(f"     Fix: {issue.get('suggestion', '?')}")

    score = calculate_score(issues)
    print(f"\n⭐ Code Score: {score}/100")
    print("\n🎉 AI Review test complete!")

if __name__ == "__main__":
    asyncio.run(test_ai_review())