"""Rule-based work experience extraction from resume text."""

import re


SECTION_HEADERS = {
    "work experience", "professional experience", "employment history",
    "work history", "experience", "employment", "career history",
    "internships", "internship experience", "relevant experience",
    "career experience", "professional background", "work and experience",
    "work experience and internships",
}
STOP_HEADERS = {
    "education", "academic background", "skills", "technical skills",
    "projects", "personal projects", "certifications", "achievements",
    "awards", "interests", "languages", "references", "summary",
    "professional summary", "profile", "personal profile",
    "career objective", "objective", "about me",
}
MONTH = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|"
    r"jun(?:e)?|jul(?:y)?|aug(?:ust)?|sept?(?:ember)?|"
    r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
)
DATE = (
    rf"(?:{MONTH}\s+(?:19|20)\d{{2}}"
    rf"|(?:19|20)\d{{2}}-(?:0[1-9]|1[0-2])" +
    rf"|(?:19|20)\d{{2}}"
    rf"|(?:0?[1-9]|1[0-2])[/.-](?:(?:19|20))?\d{{2}})"
)
DATE_RANGE_PATTERN = re.compile(
    rf"^\s*({DATE})\s*(?:-|–|—|to)\s*"
    rf"(present|current|now|{DATE})\s*$", re.IGNORECASE,
)
INLINE_DATE_RANGE_PATTERN = re.compile(
    rf"^(?P<heading>.+?)\s+(?P<start>{DATE})\s*"
    rf"(?:-|–|—|to)\s*(?P<end>present|current|now|{DATE})\s*$",
    re.IGNORECASE,
)
BULLET_PATTERN = re.compile(r"^\s*(?:[-*•▪◦]|\d+[.)])\s*")
ROLE_HEADING_PATTERN = re.compile(
    r"^.{2,100}(?:\s+\|\s+|\s+at\s+|\s+@\s+|\s+[–—]\s+).{2,100}$",
    re.IGNORECASE,
)


def _clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip()


def _is_header(line: str, headers: set[str]) -> bool:
    return re.sub(r"[:\s]+$", "", line.lower()).strip() in headers


def _extract_experience_section(text: str) -> list[str]:
    lines = [_clean_line(line) for line in text.splitlines()]
    lines = [line for line in lines if line]
    start = next(
        (index + 1 for index, line in enumerate(lines)
         if _is_header(line, SECTION_HEADERS)),
        None,
    )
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
    """Split entries without leaking the next role heading into prior details."""
    entries = []
    metadata = []
    description = []
    pending = []
    current_start = None
    current_end = None
    active = False

    for line in lines:
        inline_match = INLINE_DATE_RANGE_PATTERN.match(line)
        if inline_match and not ROLE_HEADING_PATTERN.match(
            inline_match.group("heading").strip()
        ):
            inline_match = None

        match = DATE_RANGE_PATTERN.match(line)

        if inline_match:
            start_date = inline_match.group("start").strip()
            end_date = inline_match.group("end").strip()
            inline_heading = inline_match.group("heading").strip()
        elif match:
            start_date = match.group(1).strip()
            end_date = match.group(2).strip()
            inline_heading = None
        else:
            start_date = None
            end_date = None
            inline_heading = None

        if start_date is not None:
            if active:
                if inline_heading:
                    description.extend(pending)
                    next_metadata = [inline_heading]
                else:
                    # A pending role heading belongs to the next date range,
                    # not to the description of the role being completed.
                    heading_index = next(
                        (
                            index for index, item in enumerate(pending)
                            if ROLE_HEADING_PATTERN.match(item)
                        ),
                        None,
                    )
                    if heading_index is None:
                        description.extend(pending)
                        next_metadata = []
                    else:
                        description.extend(pending[:heading_index])
                        next_metadata = pending[heading_index:]

                entries.append(
                    (metadata, description, current_start, current_end)
                )
                metadata = next_metadata
                pending = []
                description = []
            else:
                metadata = pending
                pending = []
                if inline_heading:
                    metadata.append(inline_heading)

            current_start = start_date
            current_end = end_date
            active = True
        elif not active:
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
    lines = [
        BULLET_PATTERN.sub("", line).strip()
        for line in metadata if line.strip()
    ]
    if not lines:
        return None, None
    first = lines[0]
    if " | " in first:
        title, company = first.split(" | ", 1)
        return title.strip() or None, company.strip() or None
    at_match = re.match(r"(.+?)\s+(?:at|@)\s+(.+)", first, re.IGNORECASE)
    if at_match:
        return at_match.group(1).strip(), at_match.group(2).strip()
    dash_match = re.match(r"(.+?)\s+[–—]\s+(.+)", first)
    if dash_match:
        return dash_match.group(1).strip(), dash_match.group(2).strip()
    return first or None, lines[1] if len(lines) > 1 else None


def extract_work_experience(text: str) -> list[dict]:
    """Extract experience from a labeled resume section using heuristics."""
    if not isinstance(text, str) or not text.strip():
        return []
    section_lines = _extract_experience_section(text)
    if not section_lines:
        return []

    results = []
    for metadata, description_lines, start_date, end_date in _split_entries(section_lines):
        title, company = _extract_title_and_company(metadata)
        responsibilities = [
            BULLET_PATTERN.sub("", line).strip()
            for line in description_lines if line.strip()
        ]
        responsibilities = [item for item in responsibilities if item]
        is_current = end_date.lower() in {"present", "current", "now"}
        results.append({
            "job_title": title,
            "company_name": company,
            "start_date": start_date,
            "end_date": None if is_current else end_date,
            "is_current": is_current,
            "description": " ".join(responsibilities) or None,
        })
    return results
