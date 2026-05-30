import httpx
import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# Base headers for all GitHub API calls
def get_headers():
    return {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept"       : "application/vnd.github.v3+json",
        "Content-Type" : "application/json"
    }

# Severity emoji badges
SEVERITY_EMOJI = {
    "critical": "🔴",
    "warning" : "🟡",
    "info"    : "🔵"
}


# Post a summary comment on the PR
async def post_summary_comment(
    repo_name : str,
    pr_number : int,
    issues    : list[dict],
    score     : int
) -> bool:
    url = f"https://api.github.com/repos/{repo_name}/issues/{pr_number}/comments"

    # Count issues by severity
    critical = sum(1 for i in issues if i.get("severity") == "critical")
    warning  = sum(1 for i in issues if i.get("severity") == "warning")
    info     = sum(1 for i in issues if i.get("severity") == "info")

    # Score emoji
    if score >= 80:
        score_emoji = "🟢"
    elif score >= 60:
        score_emoji = "🟡"
    else:
        score_emoji = "🔴"

    # Build summary message
    body = f"""## 🤖 AI Code Review Complete

{score_emoji} **Score: {score}/100**

| Severity | Count |
|----------|-------|
| 🔴 Critical | {critical} |
| 🟡 Warning  | {warning}  |
| 🔵 Info     | {info}     |
| **Total**   | **{len(issues)}** |

"""
    # Add each issue to summary
    if issues:
        body += "### Issues Found\n\n"
        for issue in issues:
            emoji    = SEVERITY_EMOJI.get(issue.get("severity", "info"), "🔵")
            body    += f"**{emoji} {issue.get('severity','').upper()}** — "
            body    += f"`{issue.get('file','?')}` line {issue.get('line','?')}\n"
            body    += f"> {issue.get('message','')}\n"
            body    += f"> 💡 {issue.get('suggestion','')}\n\n"
    else:
        body += "### ✅ No issues found! Great code!\n"

    body += "\n---\n*Powered by AI Code Reviewer 🤖*"

    async with httpx.AsyncClient() as client:
        response = await client.post(
            url,
            headers = get_headers(),
            json    = {"body": body}
        )
        if response.status_code == 201:
            print(f"✅ Summary comment posted on PR #{pr_number}")
            return True
        else:
            print(f"❌ Failed to post comment: {response.status_code}")
            print(response.text)
            return False


# Post inline comment on specific line
async def post_inline_comment(
    repo_name  : str,
    pr_number  : int,
    commit_sha : str,
    file_path  : str,
    line_number: int,
    severity   : str,
    message    : str,
    suggestion : str
) -> bool:
    url   = f"https://api.github.com/repos/{repo_name}/pulls/{pr_number}/comments"
    emoji = SEVERITY_EMOJI.get(severity, "🔵")

    body  = f"{emoji} **{severity.upper()}**: {message}\n\n"
    body += f"💡 **Suggestion**: {suggestion}"

    async with httpx.AsyncClient() as client:
        response = await client.post(
            url,
            headers = get_headers(),
            json    = {
                "body"      : body,
                "commit_id" : commit_sha,
                "path"      : file_path,
                "line"      : line_number,
                "side"      : "RIGHT"
            }
        )
        return response.status_code == 201


# Post all comments for a review
async def post_review_comments(
    repo_name : str,
    pr_number : int,
    issues    : list[dict],
    score     : int
) -> bool:
    # Always post summary comment
    await post_summary_comment(repo_name, pr_number, issues, score)
    print(f"✅ All comments posted for PR #{pr_number}")
    return True