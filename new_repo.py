"""Create a data repository from template/.

    python new_repo.py arm-road-stats --source-url https://example.am/hy/roads \
        --title-en "Road statistics of Armenia" --title-ru "Дорожная статистика Армении" --title-hy "Հայաստանի ճանապարհային վիճակագրություն" \
        --publisher-en "the Ministry of …" --publisher-ru "Министерство …" --publisher-hy "ՀՀ … նախարարություն"

The repository is created next to arm-repo-template (or in --parent). Only the standard library is needed.
"""

import argparse
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "template"
SKIPPED = {".venv", ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".jupyter", ".ipynb_checkpoints"}
FIELDS = ("source-url", "title-en", "title-ru", "title-hy", "publisher-en", "publisher-ru", "publisher-hy")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="repository name: arm-<topic>, lower case, hyphens")
    for field in FIELDS:
        parser.add_argument(f"--{field}", required=True)
    parser.add_argument("--parent", type=Path, default=TEMPLATE.parent.parent)
    args = parser.parse_args()
    if not re.fullmatch(r"arm(-[a-z0-9]+)+", args.name):
        parser.error("the name must look like arm-<topic>, for example arm-road-stats")
    values = {"{{" + field.upper().replace("-", "_") + "}}": getattr(args, field.replace("-", "_")).strip() for field in FIELDS}
    broken = [value for value in values.values() if not value or re.search(r'["\\\n{}]', value)]
    if broken:
        parser.error(f'empty values and the characters " \\ {{ }} are not allowed (they end up in Python and TOML strings): {broken}')
    values |= {"arm_dataset": args.name.replace("-", "_"), "arm-dataset": args.name}

    destination = args.parent.resolve() / args.name
    if destination.exists() and any(path.name != ".git" for path in destination.iterdir()):
        sys.exit(f"{destination} is not empty; nothing was written")

    marks = []
    for source in sorted(TEMPLATE.rglob("*")):
        relative = source.relative_to(TEMPLATE)
        if source.is_dir() or any(part in SKIPPED or part.endswith(".egg-info") for part in relative.parts):
            continue
        target = destination / str(relative).replace("arm_dataset", values["arm_dataset"])
        text = source.read_bytes().decode("utf-8")
        for old, new in values.items():
            text = text.replace(old, new)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))
        marks += [f"  {target.relative_to(destination).as_posix()}:{number}"
                  for number, line in enumerate(text.splitlines(), 1) if "TODO(template)" in line]
    print(f"Created {destination}\n\nPlaces to fill in ({len(marks)}):", *marks, sep="\n")
    print("\nNext: step 3 of AGENTS.md in arm-repo-template")


if __name__ == "__main__":
    main()
