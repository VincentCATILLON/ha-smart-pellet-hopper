"""Package or publish Smart Pellet Hopper from its standalone repository."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "VincentCATILLON/ha-smart-pellet-hopper"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def ha_assets(folder, output, version):
    component = folder / "custom_components/pellet_hopper"
    archive = output / f"ha-smart-pellet-hopper-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        if (folder / "LICENSE").is_file():
            z.write(folder / "LICENSE", "custom_components/pellet_hopper/LICENSE")
        for path in sorted(component.rglob("*")):
            if path.is_file() and path.suffix in {".py", ".json", ".png"} and not path.is_symlink():
                z.write(path, path.relative_to(folder))
    with zipfile.ZipFile(archive) as z:
        if z.testzip() or json.loads(z.read("custom_components/pellet_hopper/manifest.json"))["version"] != version:
            raise ValueError("Invalid Home Assistant archive")
    return [archive]


def checksums(assets):
    sums = assets[0].parent / "SHA256SUMS"
    sums.write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in assets))
    return [*assets, sums]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["package", "release"])
    args = parser.parse_args()
    manifest = ROOT / "custom_components/pellet_hopper/manifest.json"
    version = json.loads(manifest.read_text())["version"]
    if not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", version):
        parser.error("Expected a numeric major.minor.patch version")
    notes = (ROOT / "CHANGELOG.md").read_text().split(f"## {version}\n", 1)
    if len(notes) != 2 or not (body := notes[1].split("\n## ", 1)[0].strip()):
        parser.error("Missing changelog entry")
    run("python3", "-B", "-m", "unittest", "discover", "-s", "tests")
    output = ROOT / ".build" / version
    output.mkdir(parents=True, exist_ok=True)
    assets = checksums(ha_assets(ROOT, output, version))
    print(output)
    if args.command == "release":
        commit = git("rev-parse", "HEAD")
        if (git("branch", "--show-current") != "main" or git("status", "--porcelain")
                or git("ls-remote", "origin", "refs/heads/main").split()[0] != commit):
            parser.error("Publish from clean main synchronized with origin/main")
        tag = f"ha-smart-pellet-hopper@{version}"
        if not git("tag", "--list", tag):
            run("git", "tag", "-a", tag, commit, "-m", f"Smart Pellet Hopper {version}")
        if git("rev-parse", tag + "^{commit}") != commit:
            parser.error("Named tag already points to another commit")
        run("git", "push", "origin", f"refs/tags/{tag}")
        run("gh", "release", "create", version, "--repo", REPO, "--target", commit,
            "--title", f"Smart Pellet Hopper {version}", "--notes", body, *assets)


if __name__ == "__main__":
    main()
