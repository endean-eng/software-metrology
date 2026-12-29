import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LIT_DIR = REPO_ROOT / "sources" / "literature"
PRIV_DIR = REPO_ROOT / "sources" / "private"
OUT_DIR = REPO_ROOT / ".agents" / "extracted"
BIB_PATH = REPO_ROOT / "sources" / "references.bib"

FILENAME_TO_BIBKEY = {
    "Dean_2026_Recursive_Spec_Driven_Development.pdf": "dean2026rsdd",
    "TOKENME_v2_2_Specification.md": "dean2026tokenme",
    "Agent_Hardened_ADR_v1_0_1_Standard.md": "dean2026aadr",
    "Manufacturing_Mediated_Learning_Paths_FINAL (1).pdf": "kruczek2026learning",
    "FSG_Worked_Example_Automotive_Cell.pdf": "kruczek2026cell",
}


def parse_bib_metadata(bib_path: Path) -> dict:
    if not bib_path.exists():
        return {}
    raw = bib_path.read_text(encoding="utf-8")
    entries = {}
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,([^@]*)", raw, re.S):
        etype, key, body = match.group(1), match.group(2).strip(), match.group(3)
        fields = {}
        for fmatch in re.finditer(r"(\w+)\s*=\s*[\{\"]([^\n\}]+)[\}\"]", body):
            fields[fmatch.group(1).lower()] = re.sub(r"[{}]", "", fmatch.group(2)).strip()
        entries[key] = {"type": etype, **fields}
    return entries


def detect_pdf_backend():
    for mod_name, label in [("fitz", "pymupdf"), ("pypdf", "pypdf"), ("PyPDF2", "pypdf2"), ("pdfplumber", "pdfplumber")]:
        try:
            mod = __import__(mod_name)
            return (label, mod)
        except ImportError:
            continue
    return (None, None)


def extract_pdf(path: Path, backend_name: str, mod) -> tuple[int, list[tuple[int, str]]]:
    pages = []
    if backend_name == "pymupdf":
        doc = mod.open(str(path))
        for i, page in enumerate(doc, 1):
            pages.append((i, page.get_text("text").strip()))
    elif backend_name in ("pypdf", "pypdf2"):
        reader = mod.PdfReader(str(path))
        for i, page in enumerate(reader.pages, 1):
            pages.append((i, (page.extract_text() or "").strip()))
    elif backend_name == "pdfplumber":
        with mod.open(str(path)) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                pages.append((i, (page.extract_text() or "").strip()))
    return len(pages), pages


def build_pdf_toc(pages: list[tuple[int, str]]) -> str:
    toc_lines = ["=== STRUCTURAL HEADING & TABLE INDEX (Use to target exact [PAGE N] reads) ==="]
    heading_pat = re.compile(
        r"^(?:Abstract|Introduction|Conclusion|References|Appendix|\d+(?:\.\d+){0,2}\s+[A-Z][^\n]{3,90}|Table\s+\d+[^\n]{0,90}|Figure\s+\d+[^\n]{0,90})$",
        re.M,
    )
    for pnum, text in pages:
        first_line = text.splitlines()[0].strip()[:95] if text.splitlines() else "(empty)"
        hits = [m.group(0).strip() for m in heading_pat.finditer(text)][:6]
        joined = " | ".join(hits) if hits else f"Lead: {first_line}"
        toc_lines.append(f"[PAGE {pnum}] ({len(text)} chars): {joined}")
    return "\n".join(toc_lines)


def extract_docx(path: Path) -> tuple[int, str]:
    paras = []
    with zipfile.ZipFile(path, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return 0, ""
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    for p in root.iter():
        if p.tag.endswith("}p"):
            texts = [t.text for t in p.iter() if t.tag.endswith("}t") and t.text]
            line = "".join(texts).strip()
            if line:
                paras.append(line)
    return len(paras), "\n\n".join(f"=== [PARA {i}] ===\n{line}" for i, line in enumerate(paras, 1))


def extract_markdown(path: Path) -> tuple[int, str]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return len(lines), "\n".join(f"[L{i}] {line}" for i, line in enumerate(lines, 1))


def resolve_bibkey(fname: str, bib_map: dict) -> str:
    if fname in FILENAME_TO_BIBKEY:
        return FILENAME_TO_BIBKEY[fname]
    stem = Path(fname).stem
    return stem if stem in bib_map else "unmapped_reference"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bib_map = parse_bib_metadata(BIB_PATH)
    pdf_backend, pdf_mod = detect_pdf_backend()
    print(f"Detected PDF extraction backend: {pdf_backend or 'NONE'}")

    for scope, folder in [("PUBLIC", LIT_DIR), ("PRIVATE", PRIV_DIR)]:
        if not folder.exists():
            continue
        for fpath in sorted(folder.iterdir()):
            if not fpath.is_file() or fpath.name.endswith((".skim.txt", ".why.txt")):
                continue
            ext = fpath.suffix.lower()
            units, extracted, toc_text = 0, "", ""
            unit_label = "units"
            if ext == ".pdf" and pdf_backend:
                unit_label = "pages"
                units, pages = extract_pdf(fpath, pdf_backend, pdf_mod)
                extracted = "\n\n".join(f"=== [PAGE {i}] ===\n{t}" for i, t in pages)
                if units > 20 or len(extracted) > 70000:
                    toc_text = build_pdf_toc(pages)
            elif ext == ".docx":
                unit_label = "paragraphs"
                units, extracted = extract_docx(fpath)
            elif ext in (".md", ".txt"):
                unit_label = "lines"
                units, extracted = extract_markdown(fpath)

            safe_slug = re.sub(r"[^A-Za-z0-9._-]+", "_", fpath.name)
            out_file = OUT_DIR / f"{safe_slug}.extracted.txt"
            toc_file = OUT_DIR / f"{safe_slug}.toc.txt"
            if extracted:
                out_file.write_text(extracted, encoding="utf-8")
            if toc_text:
                toc_file.write_text(toc_text, encoding="utf-8")

            skim_path = fpath.parent / f"{fpath.name}.skim.txt"
            existing = skim_path.read_text(encoding="utf-8") if skim_path.exists() else ""
            is_verified = "HYDRATION_STATUS: VERIFIED" in existing

            if not is_verified:
                bibkey = resolve_bibkey(fpath.name, bib_map)
                meta = bib_map.get(bibkey, {})
                title = meta.get("title", fpath.stem)
                author = meta.get("author", "See L4 source")
                year = meta.get("year", "2026")
                ident = meta.get("doi") or meta.get("isbn") or meta.get("number") or meta.get("howpublished", "Local working artifact")
                flat = re.sub(r"\s+", " ", extracted[:1200]).strip() if extracted else ""
                preview = (flat[:500] + "...") if len(flat) > 500 else flat
                stub = (
                    f"TARGET: {fpath.name}\n"
                    f"VISIBILITY: {scope}\n"
                    f"BIBKEY: {bibkey}\n"
                    f"TITLE: {title}\n"
                    f"AUTHOR_OR_ORG: {author}\n"
                    f"YEAR: {year}\n"
                    f"IDENTIFIER: {ident}\n"
                    f"LENGTH: {units} {unit_label}\n"
                    f"HYDRATION_STATUS: STUB_AWAITING_HYDRATION\n"
                    f"EXTRACTED_SOURCE: .agents/extracted/{safe_slug}.extracted.txt\n"
                    f"TOC_INDEX: {f'.agents/extracted/{safe_slug}.toc.txt' if toc_text else 'NONE (read EXTRACTED_SOURCE directly)'}\n\n"
                    f"ONE_LINE_BLURB:\n"
                    f"- [Pending <= 160-char dense functional summary]\n\n"
                    f"SECTION_AND_PAGE_MAP:\n"
                    f"- [Pending exact [PAGE X-Y] / [PARA X-Y] / [LX-LY] structural map]\n\n"
                    f"KEY_METRICS_AND_COHORT:\n"
                    f"- [Pending exact sample denominators N, formulas, or normative clauses]\n\n"
                    f"VERBATIM_ANCHORS:\n"
                    f"- [Pending 2-4 exact verbatim quotes formatted strictly as: [PAGE N]: \"exact substring\"]\n\n"
                    f"SCOPE_LIMITS_AND_THREATS_TO_VALIDITY:\n"
                    f"- [Pending explicit methodological caveats and negative-scope boundaries]\n\n"
                    f"AUTO_HEADER_PREVIEW:\n"
                    f"- {preview}\n"
                )
                skim_path.write_text(stub, encoding="utf-8")
                skim_state = "STUB_UPDATED"
            else:
                skim_state = "VERIFIED_LOCKED"

            kb = round(len(extracted.encode("utf-8")) / 1024, 1) if extracted else 0.0
            toc_tag = "+TOC" if toc_text else "    "
            print(f"  [{scope:7}] {fpath.name:52} | {units:4} {unit_label:10} | {kb:6.1f} KB {toc_tag} | {skim_state}")


if __name__ == "__main__":
    main()
