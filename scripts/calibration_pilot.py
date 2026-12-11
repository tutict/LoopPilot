"""Repository-only selection and parity checks for the calibration policy."""

import argparse
import hashlib
import locale
import re
from pathlib import Path

DOCUMENTS = {
    "policy": "POLICY",
    "review-template": "REVIEW-TEMPLATE",
    "pilot-review": "PILOT-REVIEW",
}
RULE_ID = re.compile(r"^## (CAL-\d{2}) ", re.MULTILINE)
SOURCE_PIN = re.compile(r"<!-- source-sha256: ([0-9a-f]{64}) -->")
PROTECTED_REFERENCE = re.compile(r"\x60([^\x60\n]+)\x60|\[[^\]\n]+\]\(([^)\n]+)\)")
SIMPLIFIED_CHINESE = {
    "zh", "zh-cn", "zh-sg",
    "chinese (simplified)-china", "chinese (simplified)-singapore",
}


def _language(tag: str | None) -> str | None:
    normalized = (tag or "").strip().lower().split(".", 1)[0].replace("_", "-")
    if normalized == "en" or normalized.startswith(("en-", "english-")):
        return "en"
    if normalized in SIMPLIFIED_CHINESE or re.fullmatch(r"zh-hans(?:-[a-z0-9]+)*", normalized):
        return "zh-CN"
    return None


def validate_translation(source: Path, translation: Path) -> list[str]:
    canonical = source.read_text(encoding="utf-8")
    try:
        localized = translation.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ["translation unreadable"]
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    errors = []
    if SOURCE_PIN.findall(localized) != [digest]:
        errors.append("source pin is stale or missing")
    rules = RULE_ID.findall(canonical)
    if not rules or len(rules) != len(set(rules)) or RULE_ID.findall(localized) != rules:
        errors.append("rule identifiers differ")
    if PROTECTED_REFERENCE.findall(localized) != PROTECTED_REFERENCE.findall(canonical):
        errors.append("protected references differ")
    return errors


def translation_is_current(source: Path, translation: Path) -> bool:
    return not validate_translation(source, translation)


def resolve_document(
    directory: Path,
    preferred: str | None = None,
    host_locale: str | None = None,
    system_locale: str | None = None,
    *,
    document: str = "policy",
) -> Path:
    source, translation = document_paths(directory, document)
    for tag in (preferred, host_locale, system_locale):
        language = _language(tag)
        if language == "en":
            return source
        if language == "zh-CN":
            return translation if translation_is_current(source, translation) else source
    return source


def document_paths(directory: Path, document: str) -> tuple[Path, Path]:
    basename = DOCUMENTS[document]
    return directory / f"{basename}.md", directory / f"{basename}.zh-CN.md"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--document", choices=DOCUMENTS, default="policy")
    parser.add_argument("--language")
    parser.add_argument("--host-language")
    parser.add_argument("--system-language")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    directory = Path(__file__).resolve().parents[1] / "docs" / "calibration"
    if args.check:
        failed = False
        for document in DOCUMENTS:
            source, translation = document_paths(directory, document)
            for error in validate_translation(source, translation):
                print(f"ERROR: {translation.name}: {error}")
                failed = True
        return int(failed)
    system = args.system_language if args.system_language is not None else locale.getlocale()[0]
    print(resolve_document(directory, args.language, args.host_language, system, document=args.document))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
