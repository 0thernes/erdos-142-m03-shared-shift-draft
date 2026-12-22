"""Replay local checks on the installed Lean 4.36.0 toolchain, without Mathlib.

Use --paper to compile the manuscript with Tectonic. Use --out to retain the
build and the receipt. Relative paths work in both the project and the zip.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
LEAN = ["lean", "+leanprover/lean4:v4.36.0"]
MODULES = ["Merge.lean", "Tags.lean"]
SOURCES = ["paper.tex","sifting.tex","rectangle.tex","grids.tex","extraction.tex",
           "moments.tex","separation.tex","cubes.tex","rounding.tex","evidence.tex"]
EXAMPLES = ["bridge_checks.py", "general_tags.py", "selector_checks.py","cube_checks.py"]

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def run(args, cwd=None):
    proc = subprocess.run(args, cwd=cwd or ROOT, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    if proc.returncode:
        raise SystemExit(proc.stdout + "\nFailed " + str(args))
    return proc.stdout.strip()

def main():
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    out = args.out.absolute().resolve() if args.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    paper = ROOT / "paper"
    if not paper.is_dir():
        paper = ROOT.parent.parent / "02_Papers_and_Reports" / ROOT.name
    report = {"scope": "Auxiliary lemmas and finite identities only. No certification of the analytic proofs.",
              "lean":run(LEAN+["--version"]), "modules":{}}
    if "4.36.0" not in report["lean"]:
        raise SystemExit("Unexpected Lean version")
    for module in MODULES:
        source = ROOT/module
        data = source.read_text(encoding="utf-8-sig")
        if re.search(r"\b(sorry|admit|native_decide|axiom|unsafe)\b",data):
            raise SystemExit("Unexpected token in "+module)
        log = run(LEAN+["-j2","-DwarningAsError=true",module])
        if "sorryAx" in log or "error:" in log:
            raise SystemExit(log)
        checks = re.findall(r"depends on axioms:\s*\[([^\]]*)\]",log)
        bad = {x.strip() for c in checks for x in c.split(",")} - {"propext","Classical.choice","Quot.sound"}
        independent = log.count("does not depend on any axioms")
        if bad or len(checks)+independent != data.count("#print axioms") or not checks:
            raise SystemExit("Review the axiom output in "+module+"\n"+log)
        report["modules"][module] = {"sha256":digest(source),
            "theorems":len(re.findall(r"^(?:private )?theorem ",data,re.M)),
            "checked_axiom_reports":len(checks)+independent,"no_axioms":independent,"output":log}
        print(module, "OK", flush=True)
    for f in EXAMPLES:
        report[f] = json.loads(run([sys.executable, "-B", f]))
        print(f, "OK", flush=True)
    report["hashes"] = {f:digest(ROOT/f) for f in ["replay.py"]+EXAMPLES}
    report["tex"] = {f:digest(paper/f) for f in SOURCES}
    if args.paper:
        report["typesetter"] = run(["tectonic","--version"])
        with tempfile.TemporaryDirectory() as tmp:
            dest = out or Path(tmp)
            log = run(["tectonic","--keep-logs","--outdir",str(dest),"paper.tex"],paper)
            texlog = (dest/"paper.log").read_text(encoding="utf-8",errors="replace")
            if re.search(r"Overfull|Missing character|undefined references|Citation .+ undefined",texlog,re.I):
                raise SystemExit("Check the TeX log\n"+log)
            report["pdf_sha256"] = digest(dest/"paper.pdf")
            report["typesetter_diagnostics"] = [line for line in log.splitlines() if
                "error" in line.lower() or "warning" in line.lower()]
    receipt = json.dumps(report,ensure_ascii=False,indent=2)
    if out:
        (out/"receipt.json").write_text(receipt+"\n",encoding="utf-8")
    else:
        print(receipt)
    print("All requested checks passed.")

if __name__ == "__main__":
    main()
