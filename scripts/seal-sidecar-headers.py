import hashlib
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOKENME_REPO = REPO_ROOT.parent / "tokenme"
LIT_DIR = REPO_ROOT / "sources" / "literature"
PRIV_DIR = REPO_ROOT / "sources" / "private"
WHY_FILE = REPO_ROOT / "paper" / "preset.json.why.txt"


def detect_hash_spec() -> tuple[str, int]:
    """Inspect sibling tokenme_sync.py / tests to match exact # PAYLOAD_HASH format."""
    candidates = []
    if TOKENME_REPO.exists():
        ts_main = TOKENME_REPO / "tokenme_sync.py"
        if ts_main.exists():
            txt = ts_main.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"PAYLOAD_HASH[^\n]{0,140}", txt):
                candidates.append(m.group(0))
        tests_dir = TOKENME_REPO / "tests"
        if tests_dir.exists():
            for tf in sorted(tests_dir.glob("test_*.py")):
                ttxt = tf.read_text(encoding="utf-8", errors="replace")
                for m in re.finditer(r"#\s*PAYLOAD_HASH:\s*([A-Za-z0-9:_]+)", ttxt):
                    val = m.group(1).strip()
                    if val.upper() not in ("PENDING", "REMOTE", "NONE", "UNAVAILABLE"):
                        if val.startswith("sha256:"):
                            hex_part = val.split(":", 1)[1]
                            if re.fullmatch(r"[0-9a-fA-F]+", hex_part):
                                return ("sha256:", len(hex_part))
                        elif re.fullmatch(r"[0-9a-fA-F]+", val):
                            return ("", len(val))
    joined = "\n".join(candidates)
    prefix = "sha256:" if "sha256:" in joined else ""
    len_match = re.search(r"\{(\d+)(?:,\d+)?\}", joined)
    hex_len = int(len_match.group(1)) if len_match else 64
    return (prefix, hex_len)


def detect_payload_file_style() -> str:
    """Preserve the exact # PAYLOAD_FILE path style docs-maintainer wrote."""
    for s in sorted(LIT_DIR.glob("*.skim.txt")):
        raw = s.read_text(encoding="utf-8")
        m = re.search(r"^#\s*PAYLOAD_FILE:\s*(.+)$", raw, re.M)
        if m:
            val = m.group(1).strip()
            return "relpath" if "/" in val or "\\" in val else "basename"
    return "basename"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    prefix, hex_len = detect_hash_spec()
    path_style = detect_payload_file_style()
    print(f"  [SPEC] Detected # PAYLOAD_HASH format: prefix='{prefix}', hex_len={hex_len}, PAYLOAD_FILE style={path_style}")

    # A. Fix 3 ORPHANED_WHY_ANCHOR entries in paper/preset.json.why.txt while keeping ADR-023 4-column table intact
    if WHY_FILE.exists():
        why_raw = WHY_FILE.read_text(encoding="utf-8")
        why_fixed = (
            why_raw.replace("`page.*`", "`page`")
            .replace("`layout.layoutType`", "`layout`")
            .replace("`diagrams.font.*`", "`diagrams`")
        )
        if why_fixed != why_raw:
            WHY_FILE.write_text(why_fixed, encoding="utf-8")
            print("  [FIX]  paper/preset.json.why.txt -> updated 3 anchors to exact json_keys (`page`, `layout`, `diagrams`)")
        else:
            print("  [OK]   paper/preset.json.why.txt anchors already clean")

    # B. Stamp real # PAYLOAD_HASH across all 15 public + 4 private co-located .skim.txt sidecars
    stamped = 0
    for folder in (LIT_DIR, PRIV_DIR):
        if not folder.exists():
            continue
        for skim in sorted(folder.glob("*.skim.txt")):
            target_name = skim.name[: -len(".skim.txt")]
            target_path = folder / target_name
            if not target_path.exists():
                print(f"  [WARN] Missing co-located payload for {skim.name}")
                continue

            digest = prefix + sha256_file(target_path)[:hex_len]
            pfile_val = (
                target_path.relative_to(REPO_ROOT).as_posix()
                if path_style == "relpath"
                else target_name
            )

            raw = skim.read_text(encoding="utf-8")
            # Update TARGET: line if file was renamed (e.g. dean2026tokenme_v2_2_spec.md)
            raw = re.sub(r"^TARGET:\s*.*$", f"TARGET: {target_name}", raw, flags=re.M)
            raw = raw.replace("TOKENME_v2_2_Specification.md", "dean2026tokenme_v2_2_spec.md")

            # Strip any existing top # TOKENME SKIM SIDECAR / # PAYLOAD_* lines and prepend canonical block
            body_lines = [
                ln for ln in raw.splitlines()
                if not re.match(r"^#\s*(TOKENME SKIM SIDECAR|PAYLOAD_FILE:|PAYLOAD_HASH:)", ln)
            ]
            while body_lines and not body_lines[0].strip():
                body_lines.pop(0)

            header = [
                "# TOKENME SKIM SIDECAR",
                f"# PAYLOAD_FILE: {pfile_val}",
                f"# PAYLOAD_HASH: {digest}",
                "",
            ]
            final_text = "\n".join(header + body_lines).rstrip() + "\n"
            skim.write_text(final_text, encoding="utf-8")
            stamped += 1

    print(f"  [SEAL] Stamped verified # PAYLOAD_HASH headers on {stamped} .skim.txt sidecars")


if __name__ == "__main__":
    main()
