"""Takes the needed files out of the downloaded archive.

    python src/unpack.py

The practice days go to data/. The closed days go straight into data/closed-days.zip: their bytes
are copied, and nothing in them is read.
"""
import hashlib
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path

from days import CLOSED_DAYS, PRACTICE_DAYS

MD5 = "38b804d8bd271bd5981c7fda7f925eb8"


def fingerprint(path, method):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, method).hexdigest()


def unpack(archive, folder):
    """copies the files and gives back the size of each closed file"""
    folder = Path(folder)
    zip_path = folder / "closed-days.zip"
    if zip_path.exists():
        sys.exit(f"{zip_path} already exists. The closed days are locked, so it is not made again.")
    wanted = {day + "/singleLetters.mat": day for day in PRACTICE_DAYS + CLOSED_DAYS}
    found, closed_sizes = set(), {}
    # a half-written zip must never look like the finished one
    unfinished = folder / "closed-days.unfinished"
    with tarfile.open(archive, "r|gz") as tar, zipfile.ZipFile(unfinished, "w", zipfile.ZIP_STORED) as locked:
        for member in tar:
            name = "/".join(member.name.split("/")[-2:])
            if member.name.split("/")[-1] == "readme.pdf":
                target = folder / "readme.pdf"
            elif name in wanted and "Datasets" in member.name.split("/"):
                target = folder / name
            else:
                continue
            source = tar.extractfile(member)
            found.add(target.name if target.name == "readme.pdf" else name)
            if wanted.get(name) in CLOSED_DAYS:
                with locked.open(name, "w") as out:
                    shutil.copyfileobj(source, out)
                closed_sizes[name] = member.size
            else:
                target.parent.mkdir(exist_ok=True)
                with open(target, "wb") as out:
                    shutil.copyfileobj(source, out)
    missing = (set(wanted) | {"readme.pdf"}) - found
    if missing:
        sys.exit(f"The archive has no {', '.join(sorted(missing))}. Download it again.")
    unfinished.rename(zip_path)
    return closed_sizes


if __name__ == "__main__":
    archive = Path("data/handwritingBCIData.tar.gz")
    if not archive.exists():
        sys.exit(f"{archive} is missing. DATA.md has the download address.")
    if fingerprint(archive, "md5") != MD5:
        sys.exit(f"The fingerprint of {archive} is wrong. Delete the file and download it again.")
    for name, size in unpack(archive, "data").items():
        print(name, size, "bytes")
    print("SHA-256 of closed-days.zip:", fingerprint("data/closed-days.zip", "sha256"))
