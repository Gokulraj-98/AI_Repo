BANNED_KEYWORDS = {
    "war",
    "gun",
    "terror",
    "politics",
    "election",
    "blood",
    "hate",
}


def assert_kid_safe(text: str) -> None:
    lowered = text.lower()
    violations = [word for word in BANNED_KEYWORDS if word in lowered]
    if violations:
        raise ValueError(f"Safety policy violation: {violations}")
