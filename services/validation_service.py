import hashlib
import hmac
import json
import os
import re


def generate_salt() -> str:
    return os.urandom(16).hex()


def normalize_answer(raw_answer: str, case_sensitive: bool = False) -> str:
    """
    Normalizes both plain text answers and structured JSON answers
    (e.g., detective case suspect+evidence, timeline order, logic grid).
    """
    if raw_answer is None:
        return ""
    text = str(raw_answer).strip()

    # Attempt structured JSON canonicalization
    if (text.startswith("{") and text.endswith("}")) or (
        text.startswith("[") and text.endswith("]")
    ):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                normalized_dict = {}
                for k in sorted(parsed.keys()):
                    val = parsed[k]
                    if isinstance(val, list):
                        normalized_dict[k.strip().lower()] = sorted(
                            [str(item).strip().lower() for item in val]
                        )
                    else:
                        v_str = str(val).strip()
                        normalized_dict[k.strip().lower()] = (
                            v_str if case_sensitive else v_str.lower()
                        )
                return json.dumps(normalized_dict, separators=(",", ":"), sort_keys=True)
            if isinstance(parsed, list):
                # Ordered sequence (e.g. Timeline Puzzle)
                items = [
                    str(item).strip() if case_sensitive else str(
                        item).strip().lower()
                    for item in parsed
                ]
                return json.dumps(items, separators=(",", ":"))
        except (ValueError, TypeError):
            pass

    # Collapse internal whitespace for plain-text responses
    text = re.sub(r"\s+", " ", text)
    return text if case_sensitive else text.lower()


def hash_answer(plain_answer: str, salt: str, case_sensitive: bool = False) -> str:
    normalized = normalize_answer(plain_answer, case_sensitive=case_sensitive)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        normalized.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return digest.hex()


def verify_answer(
    submitted_answer: str,
    stored_hash: str,
    salt: str,
    alias_hashes_json: str = "[]",
    case_sensitive: bool = False,
) -> bool:
    if not submitted_answer or not str(submitted_answer).strip():
        return False

    candidate_hash = hash_answer(
        submitted_answer, salt, case_sensitive=case_sensitive)
    if hmac.compare_digest(candidate_hash, stored_hash):
        return True

    try:
        aliases = json.loads(alias_hashes_json or "[]")
    except (ValueError, TypeError):
        aliases = []

    for alias_hash in aliases:
        if hmac.compare_digest(candidate_hash, alias_hash):
            return True
    return False
