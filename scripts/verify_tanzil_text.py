"""Read-only structural verifier for a Tanzil pipe-delimited Quran text snapshot.

Does not establish provenance, recitation/canonical correctness, translation
quality, scholarly approval, or permission for any use beyond recorded terms.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path

EXPECTED_AYAH_COUNTS = [7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]
RECORD = re.compile(r"^(\\d+)\\|(\\d+)\\|(.+)$")

def verify(path: Path) -> dict:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    errors, warnings = [], []
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        return {"status":"FAIL", "sha256":digest, "bytes":len(raw), "errors":[f"Invalid UTF-8: {exc}"], "warnings":[]}
    if raw.startswith(b"\\xef\\xbb\\xbf"):
        warnings.append("UTF-8 BOM present; preserve original bytes and do not strip it in-place.")
    records, ids = [], set()
    copyright_lines = [line for line in text.splitlines() if line.startswith("#")]
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        m = RECORD.fullmatch(line)
        if not m:
            errors.append(f"Line {line_no}: malformed record")
            continue
        surah, ayah, arabic = int(m.group(1)), int(m.group(2)), m.group(3)
        if not 1 <= surah <= 114:
            errors.append(f"Line {line_no}: surah outside 1..114")
            continue
        if not 1 <= ayah <= EXPECTED_AYAH_COUNTS[surah-1]:
            errors.append(f"Line {line_no}: ayah outside expected range for surah {surah}")
        if not arabic.strip():
            errors.append(f"Line {line_no}: empty Arabic text")
        if not any("\\u0600" <= ch <= "\\u06ff" for ch in arabic):
            errors.append(f"Line {line_no}: Arabic Unicode text not found")
        key = (surah, ayah)
        if key in ids:
            errors.append(f"Line {line_no}: duplicate locator {surah}:{ayah}")
        ids.add(key)
        records.append(key)
    expected = [(s, a) for s, count in enumerate(EXPECTED_AYAH_COUNTS, 1) for a in range(1, count+1)]
    if records != expected:
        mismatch = next((i for i,(got,want) in enumerate(zip(records, expected),1) if got != want), None)
        errors.append(f"Locator sequence does not exactly match expected 114-surah sequence (first mismatch index: {mismatch}; actual records: {len(records)}, expected: {len(expected)})")
    notice = "\\n".join(copyright_lines).lower()
    if "tanzil" not in notice or "copyright" not in notice or "license" not in notice:
        warnings.append("Tanzil copyright/license notice not fully detectable in comment lines; verify original notice manually.")
    if "simple" in notice:
        edition = "Simple"
    elif "uthmani" in notice:
        edition = "Uthmani"
    else:
        edition = "not_detected"
        warnings.append("Edition label not detected in embedded notice.")
    return {"status":"PASS" if not errors else "FAIL", "artifact":path.name, "bytes":len(raw), "sha256":digest, "edition_detected":edition, "record_count":len(records), "surah_count":len(set(s for s,_ in records)), "first_locator":list(records[0]) if records else None, "last_locator":list(records[-1]) if records else None, "duplicate_locator_count":len(records)-len(ids), "copyright_comment_lines":len(copyright_lines), "errors":errors, "warnings":warnings, "scope_note":"Structural checks only. Does not prove official download provenance, textual authenticity, recitation correctness, license compliance, or scholarly approval."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("artifact", type=Path)
    p.add_argument("--json", action="store_true")
    args=p.parse_args(argv)
    result=verify(args.artifact)
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else f"{result['status']}: {result.get('record_count')} records; sha256={result['sha256']}\\n"+"\\n".join(result['errors']+result['warnings']))
    return 0 if result["status"]=="PASS" else 1
if __name__=="__main__":
    sys.exit(main())
