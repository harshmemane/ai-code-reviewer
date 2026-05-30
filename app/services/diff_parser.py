from unidiff import PatchSet
from dataclasses import dataclass

# This defines what a single code chunk looks like
@dataclass
class ParsedChunk:
    file_path    : str
    language     : str
    added_lines  : list[dict]  # lines that were added
    removed_lines: list[dict]  # lines that were removed
    context      : str         # the actual code text


# Detect programming language from file extension
def detect_language(file_path: str) -> str:
    extensions = {
        ".py"  : "python",
        ".js"  : "javascript",
        ".ts"  : "typescript",
        ".java": "java",
        ".kt"  : "kotlin",
        ".go"  : "go",
        ".rs"  : "rust",
        ".cpp" : "cpp",
        ".c"   : "c",
        ".cs"  : "csharp",
        ".rb"  : "ruby",
        ".php" : "php",
        ".html": "html",
        ".css" : "css",
        ".sql" : "sql",
    }
    # Get extension from file path
    for ext, lang in extensions.items():
        if file_path.endswith(ext):
            return lang
    return "unknown"


# Main function — parses a raw diff into structured chunks
def parse_diff(raw_diff: str) -> list[ParsedChunk]:
    chunks = []

    try:
        # Use unidiff library to parse the diff
        patch = PatchSet(raw_diff)

        for patched_file in patch:
            file_path = patched_file.path
            language  = detect_language(file_path)

            added_lines   = []
            removed_lines = []
            context_lines = []

            # Loop through each hunk (section of changes)
            for hunk in patched_file:
                for line in hunk:
                    if line.is_added:
                        added_lines.append({
                            "line_number": line.target_line_no,
                            "content"    : line.value.rstrip()
                        })
                        context_lines.append(f"+ {line.value.rstrip()}")

                    elif line.is_removed:
                        removed_lines.append({
                            "line_number": line.source_line_no,
                            "content"    : line.value.rstrip()
                        })
                        context_lines.append(f"- {line.value.rstrip()}")

                    else:
                        context_lines.append(f"  {line.value.rstrip()}")

            # Only include files that actually changed
            if added_lines or removed_lines:
                chunks.append(ParsedChunk(
                    file_path     = file_path,
                    language      = language,
                    added_lines   = added_lines,
                    removed_lines = removed_lines,
                    context       = "\n".join(context_lines)
                ))

    except Exception as e:
        print(f"❌ Error parsing diff: {e}")

    return chunks


# Split large diffs into smaller chunks (max 300 lines each)
def split_into_chunks(chunks: list[ParsedChunk], max_lines: int = 300) -> list[ParsedChunk]:
    result = []

    for chunk in chunks:
        lines = chunk.context.split("\n")

        # If small enough, keep as is
        if len(lines) <= max_lines:
            result.append(chunk)
            continue

        # Split into smaller pieces
        for i in range(0, len(lines), max_lines):
            piece = lines[i:i + max_lines]
            result.append(ParsedChunk(
                file_path     = chunk.file_path,
                language      = chunk.language,
                added_lines   = chunk.added_lines,
                removed_lines = chunk.removed_lines,
                context       = "\n".join(piece)
            ))

    return result