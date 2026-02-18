"""Custom log parser tool for the Data Pipeline Debugger team.

Parses pipeline error logs and extracts structured information
including error types, timestamps, severity, and affected components.
"""

import re
from collections import Counter

from crewai.tools import tool


@tool("Log Parser")
def log_parser_tool(log_text: str) -> str:
    """Parse pipeline error logs and extract structured error information.

    Analyzes raw log text to identify error patterns, categorize them by type,
    and provide frequency counts. Useful for quickly understanding the scope
    and nature of pipeline failures.

    Args:
        log_text: Raw pipeline log text containing error messages.

    Returns:
        Structured summary of errors found in the logs.
    """
    lines = log_text.strip().split("\n")
    total_lines = len(lines)

    error_lines = [l for l in lines if re.search(r"\b(ERROR|FATAL|WARN)\b", l, re.IGNORECASE)]
    error_count = len(error_lines)

    # Categorize errors
    categories = {
        "Connection/Network": r"(?i)(connection|timeout|refused|unreachable|network|socket|dns)",
        "Schema/Data": r"(?i)(schema|serializ|deserializ|parse|format|invalid|malformed|type\s*mismatch)",
        "Permission/Auth": r"(?i)(permission|denied|unauthorized|forbidden|access|auth|credential)",
        "Memory/Resource": r"(?i)(oom|out\s*of\s*memory|heap|gc|memory|resource\s*exhaust)",
        "Checkpoint/State": r"(?i)(checkpoint|state|snapshot|recovery|restore|savepoint)",
        "Throttling/Rate": r"(?i)(throttl|rate\s*limit|slow\s*down|backpressure|capacity)",
        "S3/Storage": r"(?i)(s3|storage|bucket|object|blob|write\s*fail|read\s*fail)",
        "Kafka/Kinesis": r"(?i)(kafka|kinesis|shard|partition|offset|consumer|producer|broker)",
    }

    categorized = {}
    for category, pattern in categories.items():
        matches = [l for l in error_lines if re.search(pattern, l)]
        if matches:
            categorized[category] = matches

    # Extract timestamps
    timestamp_pattern = r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}"
    timestamps = []
    for line in error_lines:
        match = re.search(timestamp_pattern, line)
        if match:
            timestamps.append(match.group())

    # Build summary
    summary_parts = [
        f"## Log Analysis Summary",
        f"- **Total log lines**: {total_lines}",
        f"- **Error/Warning lines**: {error_count}",
        f"- **Error rate**: {error_count / max(total_lines, 1) * 100:.1f}%",
    ]

    if timestamps:
        summary_parts.append(f"- **Time range**: {timestamps[0]} to {timestamps[-1]}")

    summary_parts.append(f"\n## Error Categories")
    for category, matches in categorized.items():
        summary_parts.append(f"\n### {category} ({len(matches)} occurrences)")
        for sample in matches[:3]:
            summary_parts.append(f"  - `{sample.strip()[:150]}`")
        if len(matches) > 3:
            summary_parts.append(f"  - ... and {len(matches) - 3} more")

    # Uncategorized errors
    categorized_lines = set()
    for matches in categorized.values():
        categorized_lines.update(matches)
    uncategorized = [l for l in error_lines if l not in categorized_lines]
    if uncategorized:
        summary_parts.append(f"\n### Uncategorized ({len(uncategorized)} occurrences)")
        for sample in uncategorized[:3]:
            summary_parts.append(f"  - `{sample.strip()[:150]}`")

    return "\n".join(summary_parts)
