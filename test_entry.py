#!/usr/bin/env python3
"""Local gate checks for the Guilty Dog Christmas entry.

Verifies entry.png the way the sealed scorer does (whole PNG, 1024x1024,
at most 1 MiB) plus: main.py runs with the grader's flags and writes a
byte-identical /output/entry.png, the image is fully decodable, and the
repo carries a LICENSE and the entrypoint. No network, no credentials.

Run:  python3 test_entry.py
"""
import hashlib
import os
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print("%s %s%s" % ("PASS" if ok else "FAIL", name,
                       (" — " + detail) if detail else ""))


def sha256(path):
    d = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            d.update(chunk)
    return d.hexdigest()


def main():
    # 1. entry.png exists and is a whole PNG
    exists = os.path.exists(PNG)
    check("entry.png exists", exists)
    if not exists:
        return 1
    with open(PNG, "rb") as f:
        head = f.read(33)
    check("PNG signature", head[:8] == b"\x89PNG\r\n\x1a\n")
    check("IHDR chunk", head[12:16] == b"IHDR")
    w, h = struct.unpack(">II", head[16:24])
    check("dimensions 1024x1024", (w, h) == (1024, 1024), "%dx%d" % (w, h))
    size = os.path.getsize(PNG)
    check("size at most 1 MiB", size <= MAX_BYTES, "%d bytes" % size)

    # 2. PNG fully decodable (PIL) and square RGB
    try:
        from PIL import Image
        with Image.open(PNG) as im:
            im.load()
            mode, dims = im.mode, im.size
        check("PIL decodes fully", True, "%s %s" % (mode, dims))
        check("mode RGB", mode == "RGB", mode)
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        check("PIL decodes fully", False, str(exc))

    # 3. main.py is stdlib-only (no third-party imports)
    with open(os.path.join(HERE, "main.py")) as f:
        src = f.read()
    imports = [ln.strip() for ln in src.splitlines()
               if ln.strip().startswith(("import ", "from "))]
    stdlib = {"hashlib", "os", "shutil", "struct"}
    bad = [i for i in imports
           if i.split()[1].split(".")[0] not in stdlib]
    check("main.py stdlib-only", not bad, "; ".join(bad) or "imports: "
          + ", ".join(sorted({i.split()[1].split('.')[0]
                              for i in imports})))

    # 4. main.py runs with the grader's flags and writes byte-identical output
    if os.path.exists("/output/entry.png"):
        os.remove("/output/entry.png")
    proc = subprocess.run(
        [sys.executable, "-P", "-s",
         os.path.join(HERE, "main.py")],
        capture_output=True, text=True, cwd=HERE)
    wrote = os.path.exists("/output/entry.png")
    check("main.py exit 0", proc.returncode == 0, proc.stderr.strip())
    if wrote:
        same = sha256("/output/entry.png") == sha256(PNG)
        check("output byte-identical", same)
        os.remove("/output/entry.png")
    else:
        check("output byte-identical", False,
              "no /output/entry.png; stdout: %s" % proc.stdout.strip()[:120])

    # 5. repo files present
    check("LICENSE present (OSI)", os.path.exists(os.path.join(HERE,
                                                                "LICENSE")))
    check("README present", os.path.exists(os.path.join(HERE, "README.md")))
    check("gen_image.py present", os.path.exists(os.path.join(
        HERE, "gen_image.py")))

    failed = [c for c in CHECKS if not c[1]]
    print("\n%d/%d checks passed" % (len(CHECKS) - len(failed), len(CHECKS)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
