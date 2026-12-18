"""Build the text update on Linux or Windows with Python 3.12 and .NET 10."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "LibOrbisPkg-223b1a2a6640bd7385c6ee264e401b94972da7b8"
PYTHON = [sys.executable, "-X", "utf8", "-B"]


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def compile_assets():
    zig = [*PYTHON, "-m", "ziglang"]
    target = ["-target", "x86_64-freestanding-none"]
    os.environ["ZIG_GLOBAL_CACHE_DIR"] = str(ROOT / "zcg")
    os.environ["ZIG_LOCAL_CACHE_DIR"] = str(ROOT / "zcl")
    run(*PYTHON, "atlas7.py")
    run(*PYTHON, "catalog.py")
    run(*zig, "cc", *target, "-mcpu=x86_64", "-O2", "-ffreestanding", "-fPIE",
        "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-mno-red-zone", "-fno-builtin", "-g0", "-c", "language.c", "-o", "language.o")
    run(*zig, "cc", *target, "-c", "menu.S", "-o", "menu.o")
    run(*zig, "ld.lld", "-e", "drawText", "-T", "layout.ld", "menu.o", "language.o",
        "-o", "locale.elf")
    run(*PYTHON, "emulate.py")
    run(*PYTHON, "language_module.py")


def package():
    # Keep the reference library unchanged. Only the base app needs a keystone.
    source = (LIB / "LibOrbisPkg/PFS/PfsProperties.cs").read_text(encoding="utf-8-sig")
    old = 'if(isApp && props.RootDir.GetFile("sce_sys/keystone") == null)'
    new = 'if(props.VolumeType == GP4.VolumeType.pkg_ps4_app && props.RootDir.GetFile("sce_sys/keystone") == null)'
    if source.count(old) != 1:
        raise ValueError("Unexpected LibOrbisPkg revision")
    local = ROOT / "PfsProperties.cs"
    patched = source.replace(old, new)
    if not local.exists():
        with local.open("x", encoding="utf-8") as output:
            output.write(patched)
    if local.read_text(encoding="utf-8") != patched:
        raise ValueError("Unexpected PfsProperties.cs in build folder")
    run("dotnet", "run", "--project", "Package.csproj", "--configuration", "Release")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package-only", action="store_true",
                        help="Reuse previously compiled and verified assets")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O")
    if (ROOT / "patch.pkg").exists():
        parser.error("patch.pkg already exists. Start in a clean folder.")
    run(*PYTHON, "verify.py")
    if not args.package_only:
        compile_assets()
    package()
