"""Conservative removal of document labels before retrieval and chunking.

Uncertain prose is retained. Publication and upload titles remain metadata.
"""

import re


SECTION_LABEL = re.compile(
    r"(?:ABSTRAK|ABSTRACT|PENDAHULUAN|TINJAUAN\s+PUSTAKA|"
    r"LANDASAN\s+TEORI|METODE\s+PENELITIAN|HASIL\s+DAN\s+PEMBAHASAN|"
    r"KESIMPULAN\s+DAN\s+SARAN|KESIMPULAN|PEMBAHASAN)",
    re.IGNORECASE,
)
NUMBER_PREFIX = re.compile(r"^\s*(?:BAB\s+(?:[IVXLCDM]+|\d{1,2})|\d{1,2}(?:\.\d{1,2})*\.?)\s+", re.IGNORECASE)
CONNECTORS = {"dan", "atau", "dalam", "terhadap", "untuk", "pada", "di", "ke", "dari", "dengan", "sebagai", "yang", "serta", "secara"}
SENTENCE_OPENERS = {"walaupun", "namun", "meskipun", "selain", "oleh", "sementara"}


def _heading_words(value):
    words = value.split()
    if not 2 <= len(words) <= 12 or any(char in value for char in ".!?%;=|"):
        return False
    prominent = 0
    long_word = False
    for word in words:
        bare = word.strip("():,–-\"'“”")
        if not bare:
            continue
        if bare.casefold() in CONNECTORS:
            continue
        if bare.isupper() and len(bare) <= 8:
            prominent += 1
            long_word = long_word or (len(bare) > 4 and "/" not in bare)
        elif bare[0].isupper() and bare[1:].islower():
            prominent += 1
            long_word = long_word or len(bare) > 4
        else:
            return False
    return prominent >= 2 and long_word


def _strip_line(line, title):
    value = " ".join(line.split())
    if not value:
        return "", False

    if title:
        normalized_title = " ".join(str(title).split()).strip(" .:–-")
        if normalized_title and value.casefold().startswith(normalized_title.casefold()):
            remainder = value[len(normalized_title):]
            if not remainder or remainder[0].isspace() or remainder[0] in ":–-":
                value = remainder.lstrip(" :–-")
                if not value:
                    return "", True

    numbered = NUMBER_PREFIX.match(value)
    if numbered:
        remainder = value[numbered.end():]
        if value[:numbered.end()].lstrip().casefold().startswith("bab "):
            cleaned, identified = _strip_line(remainder, None)
            if identified:
                return cleaned, True
            return (remainder, True) if len(remainder.split()) >= 7 and "." in remainder else ("", True)
        if _heading_words(remainder):
            return "", True
        cleaned, identified = _strip_line(remainder, None)
        if identified:
            return cleaned, True

    label = SECTION_LABEL.match(value)
    if label and (len(value) == label.end() or value[label.end()].isspace() or value[label.end()] in ".:–-"):
        remainder = value[label.end():].strip(" .:–-")
        if not remainder:
            return "", True
        label_text = value[:label.end()]
        if (label_text.isupper() or value[label.end()] in ".:–-"
                or (remainder[0].isupper() and len(remainder.split()) >= 6)):
            return remainder, True

    if _heading_words(value):
        return "", True

    # A heading and a sentence can occupy one extracted line. Require a
    # heading-shaped prefix and a clear sentence opener before trimming it.
    words = value.split()
    for index in range(3, min(len(words) - 6, 12)):
        if words[index].casefold().strip(",:") in SENTENCE_OPENERS:
            prefix = " ".join(words[:index])
            suffix = " ".join(words[index:])
            if _heading_words(prefix) and re.search(r"[.!?]", suffix):
                return suffix, True
    return value, False


def strip_structural_headings(text, *, title=None):
    """Return cleaned narrative and number of labels removed.

    Line boundaries are evidence. Only strong inline labels are removed from
    a flattened paragraph; unknown headings stay as source text.
    """
    result = []
    removed = 0
    for line in str(text or "").splitlines():
        cleaned, identified = _strip_line(line, title)
        removed += int(identified)
        if cleaned:
            result.append(cleaned)
    return "\n".join(result), removed
