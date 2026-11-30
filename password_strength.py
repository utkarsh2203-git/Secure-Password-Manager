import re

COMMON_PASSWORDS = {
    "password", "123456", "12345678", "123456789", "qwerty", "password123",
    "letmein", "admin", "welcome", "iloveyou", "monkey", "dragon", "111111",
}

LABELS = {0: "Weak", 1: "Weak", 2: "Fair", 3: "Good"}


def check_strength(password: str):
    """Returns (score 0-5, label) where label is Weak, Fair, Good or Strong."""
    if not password or password.lower() in COMMON_PASSWORDS:
        return 0, "Weak"

    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if re.search(r"[a-z]", password) and re.search(r"[A-Z]", password):
        score += 1
    if re.search(r"\d", password):
        score += 1
    if re.search(r"[^A-Za-z0-9]", password):
        score += 1

    label = "Strong" if score >= 4 else LABELS[score]
    return score, label
