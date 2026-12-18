"""Rebuild the distributable skill from its editable source."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
source = root / "skills" / "agent-native-bootstrap"
assert (source / "SKILL.md").is_file()
with ZipFile(root / "agent-native-bootstrap.zip", "w") as archive:
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source.parent)
        if any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            continue
        if path.is_file() and path.suffix != ".pyc":
            entry = ZipInfo(relative.as_posix())
            entry.external_attr = (0o100755 if path.stat().st_mode & 0o111 else 0o100644) << 16
            archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
