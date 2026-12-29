import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LIT_DIR = REPO_ROOT / "sources" / "literature"
PRIV_DIR = REPO_ROOT / "sources" / "private"
EXTRACTED_DIR = REPO_ROOT / ".agents" / "extracted"

REQUIRED_HEADERS = [
    "# TOKENME SKIM SIDECAR",
    "# PAYLOAD_FILE:",
    "# PAYLOAD_HASH:",
    "TARGET:",
    "VISIBILITY:",
    "BIBKEY:",
    "HYDRATION_STATUS: VERIFIED",
    "ONE_LINE_BLURB:",
    "SECTION_AND_PAGE_MAP:",
    "KEY_METRICS_AND_COHORT:",
    "VERBATIM_ANCHORS:",
    "SCOPE_LIMITS_AND_THREATS_TO_VALIDITY:",
]


def norm(text: str) -> str:
    dehyphen = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)
    return re.sub(r"[^a-z0-9]+", " ", dehyphen.lower()).strip()


def load_units(extracted_text: str) -> dict[str, str]:
    units = {}
    for m in re.finditer(r"===\s*\[(PAGE|PARA)\s+(\d+)\]\s*===\n(.*?)(?=\n===\s*\[(?:PAGE|PARA)\s+\d+\]|\Z)", extracted_text, re.S):
        units[f"{m.group(1)} {m.group(2)}"] = m.group(3)
    return units


def main():
    only_verified = "--verified-only" in sys.argv
    skims = []
    for scope, folder in [("PUBLIC", LIT_DIR), ("PRIVATE", PRIV_DIR)]:
        if folder.exists():
            for f in sorted(folder.glob("*.skim.txt")):
                skims.append((scope, f))

    failures = 0
    checked = 0
    stubs = 0

    for scope, spath in skims:
        raw = spath.read_text(encoding="utf-8")
        if "HYDRATION_STATUS: STUB_" in raw:
            stubs += 1
            if not only_verified:
                has_hash = bool(re.search(r"^#\s*PAYLOAD_HASH:\s*(?!PENDING)\S+", raw, re.M))
                tag = "HASH_OK" if has_hash else "NO_HASH"
                print(f"  [STUB:{tag}] {spath.relative_to(REPO_ROOT)}")
            continue

        checked += 1
        errs = []
        for req in REQUIRED_HEADERS:
            if req not in raw:
                errs.append(f"Missing header '{req}'")
        if re.search(r"^#\s*PAYLOAD_HASH:\s*PENDING", raw, re.M):
            errs.append("# PAYLOAD_HASH is still PENDING")
        if "AUTO_HEADER_PREVIEW:" in raw or "EXTRACTED_SOURCE:" in raw:
            errs.append("Leftover stub fields (EXTRACTED_SOURCE / AUTO_HEADER_PREVIEW) not removed")
        if scope == "PUBLIC" and re.search(r"sources[/\\]private|\.agents[/\\]|flame-weeding|Bobo|Wiz3rd", raw, re.I):
            errs.append("Public sidecar contains private/unsanitized terms or .agents/ paths")

        line_count = len(raw.splitlines())
        if line_count > 90:
            errs.append(f"Exceeds 90-line density budget ({line_count} lines)")

        target_name = spath.name[: -len(".skim.txt")]
        safe_slug = re.sub(r"[^A-Za-z0-9._-]+", "_", target_name)
        ext_file = EXTRACTED_DIR / f"{safe_slug}.extracted.txt"
        if ext_file.exists():
            ext_raw = ext_file.read_text(encoding="utf-8")
            ext_norm_all = norm(ext_raw)
            unit_map = load_units(ext_raw)

            anchor_block = raw.split("VERBATIM_ANCHORS:", 1)[-1].split("SCOPE_LIMITS_AND_THREATS_TO_VALIDITY:", 1)[0]
            anchors = re.findall(r"-\s*\[((?:PAGE|PARA|L)\s*\d+(?:-\d+)?)\]:\s*\"([^\"]{12,})\"", anchor_block)
            if len(anchors) < 2:
                errs.append("VERBATIM_ANCHORS needs >= 2 quoted items matching '- [PAGE N]: \"exact quote\"'")
            for coord, quote in anchors:
                q_norm = norm(quote)
                if not q_norm:
                    continue
                if coord.startswith(("PAGE", "PARA")) and unit_map:
                    m_num = re.match(r"(PAGE|PARA)\s*(\d+)(?:-(\d+))?", coord)
                    if m_num:
                        kind, start_n = m_num.group(1), int(m_num.group(2))
                        end_n = int(m_num.group(3)) if m_num.group(3) else start_n
                        window_txt = " ".join(unit_map.get(f"{kind} {n}", "") for n in range(start_n, end_n + 1))
                        if q_norm not in norm(window_txt):
                            if q_norm in ext_norm_all:
                                errs.append(f"Quote found in document but NOT on cited [{coord}]: \"{quote[:55]}...\"")
                            else:
                                errs.append(f"Quote NOT verbatim in extracted text [{coord}]: \"{quote[:55]}...\"")
                else:
                    if q_norm not in ext_norm_all:
                        errs.append(f"Quote NOT verbatim in extracted text [{coord}]: \"{quote[:55]}...\"")

        if errs:
            failures += 1
            print(f"  [FAIL] {spath.relative_to(REPO_ROOT)}")
            for e in errs:
                print(f"         - {e}")
        else:
            print(f"  [PASS] {spath.relative_to(REPO_ROOT)} ({line_count} lines, grounded)")

    print(f"\nSummary: {checked} hydrated sidecars verified ({failures} failed), {stubs} stubs awaiting content hydration.")
    sys.exit(1 if failures > 0 else 0)


if __name__ == "__main__":
    main()
