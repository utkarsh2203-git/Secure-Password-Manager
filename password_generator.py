import secrets
import string

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"


def generate_password(length=16, upper=True, lower=True, digits=True, symbols=True) -> str:
    """Cryptographically secure random password guaranteed to include each selected set."""
    pools = []
    if lower:
        pools.append(LOWER)
    if upper:
        pools.append(UPPER)
    if digits:
        pools.append(DIGITS)
    if symbols:
        pools.append(SYMBOLS)

    if not pools:
        raise ValueError("Select at least one character set.")
    if length < len(pools):
        raise ValueError(f"Length must be at least {len(pools)}.")

    all_chars = "".join(pools)
    while True:
        password = "".join(secrets.choice(all_chars) for _ in range(length))
        # Retry until every selected set appears at least once
        if all(any(c in pool for c in password) for pool in pools):
            return password
