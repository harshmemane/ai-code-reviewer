from app.services.diff_parser import parse_diff, detect_language

# A fake diff — exactly what GitHub sends us
SAMPLE_DIFF = """--- a/hello.py
+++ b/hello.py
@@ -1,5 +1,6 @@
 def greet():
-    print("Hi")
+    print("Hello World")
+    return True
 
 def main():
     greet()
"""

def test_language_detection():
    assert detect_language("app.py")   == "python"
    assert detect_language("index.js") == "javascript"
    assert detect_language("Main.java")== "java"
    assert detect_language("style.css")== "css"
    print("✅ Language detection works!")

def test_parse_diff():
    chunks = parse_diff(SAMPLE_DIFF)

    # Should find 1 file changed
    assert len(chunks) == 1

    chunk = chunks[0]

    # Check file info
    assert chunk.file_path == "hello.py"
    assert chunk.language  == "python"

    # Should have 2 added lines
    assert len(chunk.added_lines) == 2

    # Should have 1 removed line
    assert len(chunk.removed_lines) == 1

    print(f"✅ Parsed file: {chunk.file_path}")
    print(f"✅ Language: {chunk.language}")
    print(f"✅ Added lines: {chunk.added_lines}")
    print(f"✅ Removed lines: {chunk.removed_lines}")
    print(f"✅ Context:\n{chunk.context}")

if __name__ == "__main__":
    test_language_detection()
    test_parse_diff()
    print("\n🎉 All tests passed!")