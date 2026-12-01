"""Rule-based static analysis. Each rule is a regex applied line by line."""
import re

RULES = [
    {"id": "bare-except", "pattern": r"^\s*except\s*:", "severity": "high",
     "message": "Bare 'except:' swallows every error, including KeyboardInterrupt. Catch a specific exception.",
     "langs": ["python"]},
    {"id": "eval-usage", "pattern": r"\beval\s*\(", "severity": "high",
     "message": "eval() can execute arbitrary code. Parse the input explicitly instead.",
     "langs": ["python", "javascript"]},
    {"id": "exec-usage", "pattern": r"\bexec\s*\(", "severity": "medium",
     "message": "exec() runs dynamic code. Avoid it unless there is a strong reason.",
     "langs": ["python"]},
    {"id": "hardcoded-secret",
     "pattern": r"(password|passwd|secret|api_?key|token)\s*[:=]\s*[\"'][^\"']+[\"']",
     "severity": "high",
     "message": "Possible hardcoded credential. Move it to an environment variable or a secrets manager.",
     "langs": ["*"]},
    {"id": "mutable-default", "pattern": r"def\s+\w+\(.*=\s*(\[\]|\{\})", "severity": "medium",
     "message": "Mutable default argument is shared across calls. Use None and create it inside the function.",
     "langs": ["python"]},
    {"id": "none-comparison", "pattern": r"[=!]=\s*None\b", "severity": "low",
     "message": "Compare to None with 'is' or 'is not'.",
     "langs": ["python"]},
    {"id": "loose-equality", "pattern": r"[^=!]==[^=]", "severity": "low",
     "message": "Loose equality (==) can coerce types. Prefer ===.",
     "langs": ["javascript"]},
    {"id": "var-declaration", "pattern": r"^\s*var\s+", "severity": "low",
     "message": "'var' is function-scoped and easy to misuse. Prefer 'const' or 'let'.",
     "langs": ["javascript"]},
    {"id": "console-log", "pattern": r"console\.log\(", "severity": "low",
     "message": "Leftover console.log. Remove it before shipping.",
     "langs": ["javascript"]},
    {"id": "todo-marker", "pattern": r"\b(TODO|FIXME|HACK)\b", "severity": "low",
     "message": "Unresolved TODO/FIXME/HACK marker.",
     "langs": ["*"]},
    {"id": "long-line", "pattern": r"^.{101,}$", "severity": "low",
     "message": "Line is longer than 100 characters.",
     "langs": ["*"]},
    {"id": "trailing-whitespace", "pattern": r"[ \t]+$", "severity": "low",
     "message": "Trailing whitespace.",
     "langs": ["*"]},
]

SEVERITY_WEIGHT = {"high": 10, "medium": 5, "low": 2}
SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}


def analyze_code(code: str, language: str = "python") -> list[dict]:
    lang = language.lower()
    active = [(r, re.compile(r["pattern"])) for r in RULES
              if "*" in r["langs"] or lang in r["langs"]]
    issues = []
    for line_no, line in enumerate(code.splitlines(), start=1):
        for rule, rx in active:
            if rx.search(line):
                issues.append({
                    "line": line_no,
                    "severity": rule["severity"],
                    "rule": rule["id"],
                    "message": rule["message"],
                })
    issues.sort(key=lambda i: (SEVERITY_RANK[i["severity"]], i["line"]))
    return issues


def score_issues(issues: list[dict]) -> int:
    """Start at 100 and subtract weighted penalties, capped at 100 total."""
    penalty = sum(SEVERITY_WEIGHT[i["severity"]] for i in issues)
    return max(0, 100 - min(penalty, 100))
