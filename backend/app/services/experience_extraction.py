"""Rule-based work experience extraction from resume text."""

import re


SECTION_HEADERS = {
    "work experience",
    "professional experience",
    "employment history",
    "work history",
    "experience",
}

STOP_HEADERS = {
    "education",
    "academic background",
    "skills",
    "technical skills",
    "projects",
    "personal projects",
    "certifications",
    "achievements",
    "awards",
    "interests",
    "languages",
    "references",
    "summary",
    "professional summary",
}

MONTH = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|"
    r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
)

DATE = (
    rf"(?:{MONTH}\s+(?:19|20)\d{{2}}"
    rf"|(?:19|20)\d{{2}}"
    rf"|(?:0?[1-9]|1[0-2])[/.-](?:(?:19|20))?\d{{2}})"
)

DATE_RANGE_PATTERN = re.compile(
    rf"^\s*({DATE})\s*(?:-|–|—|to)\s*"
    rf"(present|current|now|{DATE})\s*$",
    re.IGNORECASE,
)

BULLET_PATTERN = re.compile(r"^\s*(?:[-*•▪◦]|\d+[.)])\s*")


def _clean_line(line: str) -> str:
    """Normalize one extracted resume line."""
    return re.sub(r"\s+", " ", line).strip()


def _is_header(line: str, headers: set[str]) -> bool:
    """Check whether a line is a section heading."""
    normalized = re.sub(r"[:\s]+$", "", line.lower()).strip()
    return normalized in headers


def _extract_experience_section(text: str) -> list[str]:
    """Return lines inside the first recognized experience section."""
    lines = [_clean_line(line) for line in text.splitlines()]
    lines = [line for line in lines if line]

    start = None

    for index, line in enumerate(lines):
        if _is_header(line, SECTION_HEADERS):
            start = index + 1
            break

    if start is None:
        return []

    section_lines = []

    for line in lines[start:]:
        if _is_header(line, STOP_HEADERS):
            break
        section_lines.append(line)

    return section_lines


def _split_entries(
    lines: list[str],
) -> list[tuple[list[str], list[str], str, str]]:
    """Split experience entries using their date-range lines."""
    entries = []
    metadata = []
    description = []
    pending = []
    current_start = None
    current_end = None
    active = False

    for line in lines:
        match = DATE_RANGE_PATTERN.match(line)

        if match:
            if active:
                description.extend(pending)
                entries.append(
                    (metadata, description, current_start, current_end)
                )

            metadata = pending
            pending = []
            description = []
            current_start = match.group(1).strip()
            current_end = match.group(2).strip()
            active = True
            continue

        if not active:
            pending.append(line)
        elif BULLET_PATTERN.match(line):
            description.extend(pending)
            pending = []
            description.append(line)
        else:
            pending.append(line)

    if active:
        description.extend(pending)
        entries.append((metadata, description, current_start, current_end))

    return entries


def _extract_title_and_company(
    metadata: list[str],
) -> tuple[str | None, str | None]:
    """Extract likely job title and company from entry heading lines."""
    lines = [
        BULLET_PATTERN.sub("", line).strip()
        for line in metadata
        if line.strip()
    ]

    if not lines:
        return None, None

    first = lines[0]

    if " | " in first:
        title, company = first.split(" | ", 1)
        return title.strip() or None, company.strip() or None

    at_match = re.match(r"(.+?)\s+at\s+(.+)", first, re.IGNORECASE)

    if at_match:
        return at_match.group(1).strip(), at_match.group(2).strip()

    title = first
    company = lines[1] if len(lines) > 1 else None

    return title or None, company or None


def extract_work_experience(text: str) -> list[dict]:
    """
    Extract structured work experience from a labeled resume section.

    This is heuristic extraction. Missing fields remain None rather than
    being guessed.
    """
    if not isinstance(text, str) or not text.strip():
        return []

    section_lines = _extract_experience_section(text)

    if not section_lines:
        return []

    entries = _split_entries(section_lines)
    results = []

    for metadata, description_lines, start_date, end_date in entries:
        title, company = _extract_title_and_company(metadata)

        responsibilities = [
            BULLET_PATTERN.sub("", line).strip()
            for line in description_lines
            if line.strip()
        ]
        responsibilities = [item for item in responsibilities if item]

        is_current = end_date.lower() in {"present", "current", "now"}

        results.append(
            {
                "job_title": title,
                "company": company,
                "start_date": start_date,
                "end_date": None if is_current else end_date,
                "is_current": is_current,
                "responsibilities": responsibilities,
            }
        )

    return results
