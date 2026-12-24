"""Validate person records in the family archive."""

import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PEOPLE_FILE = ROOT / "data" / "people.json"

REQUIRED_FIELDS = {
    "id",
    "first_name",
    "middle_name",
    "last_name",
    "birth_year",
    "birth_date",
    "birth_place",
    "death_year",
    "death_date",
    "death_place",
    "father",
    "mother",
    "spouses",
    "family_lines",
    "biography"
}

VALID_FAMILY_LINES = {"singletary", "herrin"}


def validate_people():

    errors = []
    warnings = []

    try:
        people = json.loads(
            PEOPLE_FILE.read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: Unable to read people.json: {exc}")
        return 1

    if not isinstance(people, list):
        print("ERROR: people.json must contain a list.")
        return 1

    if any(not isinstance(p, dict) for p in people):
        print("ERROR: Every person must be an object.")
        return 1

    valid_ids = [
        p["id"] for p in people
        if isinstance(p.get("id"), str) and p["id"]
    ]

    duplicates = [
        pid for pid, count in Counter(valid_ids).items()
        if count > 1
    ]

    for pid in duplicates:
        errors.append(f"Duplicate person ID: {pid}")

    by_id = {
        p["id"]: p for p in people
        if isinstance(p.get("id"), str) and p["id"]
    }

    for p in people:

        pid = p.get("id", "UNKNOWN")

        # Required fields
        missing = REQUIRED_FIELDS - p.keys()

        if missing:
            errors.append(
                f"{pid}: Missing fields: "
                f"{', '.join(sorted(missing))}"
            )

        # Name fields
        for field in (
            "id", "first_name",
            "middle_name", "last_name"
        ):
            value = p.get(field)

            if not isinstance(value, str):
                errors.append(
                    f"{pid}: {field} must be a string"
                )
            elif field != "middle_name" and not value.strip():
                errors.append(
                    f"{pid}: {field} cannot be empty"
                )

        # Year fields
        for field in ("birth_year", "death_year"):
            value = p.get(field)

            if value is not None and type(value) is not int:
                errors.append(
                    f"{pid}: {field} must be integer or null"
                )

        # Date fields
        for field in ("birth_date", "death_date"):
            value = p.get(field)

            if value is None:
                continue

            try:
                parsed = date.fromisoformat(value)

                if parsed.isoformat() != value:
                    raise ValueError("Nonstandard date")

                year_field = field.replace("_date", "_year")
                year = p.get(year_field)

                if year is not None and year != parsed.year:
                    warnings.append(
                        f"{pid}: {field} and "
                        f"{year_field} disagree"
                    )

            except (ValueError, TypeError):
                errors.append(
                    f"{pid}: Invalid {field}: {value!r}"
                )

        # Location fields
        for field in ("birth_place", "death_place"):
            value = p.get(field)

            if value is not None and (
                not isinstance(value, str)
                or not value.strip()
            ):
                errors.append(
                    f"{pid}: {field} must be "
                    "a nonempty string or null"
                )

        # List fields
        for field in (
            "spouses", "family_lines", "biography",
            "alternate_names", "children"
        ):
            if field not in p:
                continue

            value = p[field]

            if not isinstance(value, list) or any(
                not isinstance(item, str)
                for item in value
            ):
                errors.append(
                    f"{pid}: {field} must be a list of strings"
                )

        # Family lines
        lines = p.get("family_lines")

        if isinstance(lines, list):
            for line in lines:
                if line not in VALID_FAMILY_LINES:
                    errors.append(
                        f"{pid}: Invalid family line: {line}"
                    )

        # Parent relationships
        for field in ("father", "mother"):
            target = p.get(field)

            if target is None:
                continue

            if not isinstance(target, str) or not target:
                errors.append(
                    f"{pid}: Invalid {field} reference"
                )
            elif target == pid:
                errors.append(
                    f"{pid}: Cannot be their own {field}"
                )
            elif target not in by_id:
                warnings.append(
                    f"{pid}: Unresolved {field}: {target}"
                )

        # Spouse relationships
        spouses = p.get("spouses", [])

        if isinstance(spouses, list):

            for sid in spouses:

                if not isinstance(sid, str):
                    continue

                if sid == pid:
                    errors.append(
                        f"{pid}: Cannot be their own spouse"
                    )

                elif sid not in by_id:
                    warnings.append(
                        f"{pid}: Unresolved spouse: {sid}"
                    )

                else:
                    reciprocal = by_id[sid].get("spouses")

                    if (
                        not isinstance(reciprocal, list)
                        or pid not in reciprocal
                    ):
                        errors.append(
                            f"{pid}: Non-reciprocal spouse: {sid}"
                        )

        # Chronological consistency
        birth = p.get("birth_year")
        death = p.get("death_year")

        if type(birth) is int and type(death) is int:
            if death < birth:
                errors.append(
                    f"{pid}: Death year precedes birth year"
                )

        # Optional military records
        if "military_service" in p:
            service = p["military_service"]

            if not isinstance(service, list) or any(
                not isinstance(record, dict)
                for record in service
            ):
                errors.append(
                    f"{pid}: Invalid military_service structure"
                )
            elif not service:
                warnings.append(
                    f"{pid}: Empty military_service field"
                )

        # Legacy fields
        for field in ("display_name", "years", "parents"):
            if field in p:
                warnings.append(
                    f"{pid}: Legacy field: {field}"
                )

        children = p.get("children")

        if isinstance(children, list):
            warnings.append(
                f"{pid}: Legacy children field retained"
            )

            for cid in children:
                if isinstance(cid, str) and cid not in by_id:
                    warnings.append(
                        f"{pid}: Unresolved child: {cid}"
                    )

    print("\nFAMILY ARCHIVE DATA VALIDATION")
    print("=" * 60)
    print(f"Person profiles: {len(people)}")
    print(f"Unique person IDs: {len(by_id)}")
    print(f"Errors: {len(errors)}")
    print(f"Warnings: {len(warnings)}")

    if errors:
        print("\nERRORS")
        print("-" * 60)

        for message in errors:
            print(f"ERROR: {message}")

    if warnings:
        print("\nRESEARCH AND DATA WARNINGS")
        print("-" * 60)

        for message in warnings:
            print(f"WARNING: {message}")

    if errors:
        print("\nFAIL: Data validation failed.")
        return 1

    print("\nPASS: Person data validation completed.")
    return 0


if __name__ == "__main__":
    sys.exit(validate_people())
