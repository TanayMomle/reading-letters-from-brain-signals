import io
import tarfile
import zipfile

import pytest

from days import CLOSED_DAYS, PRACTICE_DAYS
from unpack import fingerprint, unpack


def make_archive(path, names):
    with tarfile.open(path, "w:gz") as tar:
        for name in names:
            info = tarfile.TarInfo(name)
            info.size = len(name)
            tar.addfile(info, io.BytesIO(name.encode()))


def day_file(day):
    return f"handwritingBCIData/Datasets/{day}/singleLetters.mat"


def test_practice_days_are_files_and_closed_days_only_in_the_zip(tmp_path):
    days = PRACTICE_DAYS + CLOSED_DAYS
    other = f"handwritingBCIData/Datasets/{CLOSED_DAYS[0]}/sentences.mat"
    copy = f"handwritingBCIData/Other/{PRACTICE_DAYS[0]}/singleLetters.mat"
    make_archive(tmp_path / "a.tar.gz", ["handwritingBCIData/readme.pdf", other, copy] + [day_file(d) for d in days])
    sizes = unpack(tmp_path / "a.tar.gz", tmp_path)

    written = {p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()}
    assert written == {"a.tar.gz", "closed-days.zip", "readme.pdf"} | {f"{d}/singleLetters.mat" for d in PRACTICE_DAYS}
    assert (tmp_path / PRACTICE_DAYS[0] / "singleLetters.mat").read_text() == day_file(PRACTICE_DAYS[0])
    with zipfile.ZipFile(tmp_path / "closed-days.zip") as z:
        assert z.namelist() == [f"{d}/singleLetters.mat" for d in CLOSED_DAYS]
        assert z.read(z.namelist()[0]).decode() == day_file(CLOSED_DAYS[0])
    assert sizes == {f"{d}/singleLetters.mat": len(day_file(d)) for d in CLOSED_DAYS}


def test_a_missing_day_stops_with_its_name(tmp_path):
    make_archive(tmp_path / "a.tar.gz", ["x/readme.pdf"] + [day_file(d) for d in PRACTICE_DAYS + CLOSED_DAYS[1:]])
    with pytest.raises(SystemExit, match=CLOSED_DAYS[0]):
        unpack(tmp_path / "a.tar.gz", tmp_path)
    assert not (tmp_path / "closed-days.zip").exists()


def test_the_zip_is_never_made_twice(tmp_path):
    (tmp_path / "closed-days.zip").write_text("locked")
    with pytest.raises(SystemExit, match="already exists"):
        unpack(tmp_path / "a.tar.gz", tmp_path)


def test_fingerprint_of_a_known_text(tmp_path):
    # known MD5 of the three letters abc, from RFC 1321
    (tmp_path / "abc").write_text("abc")
    assert fingerprint(tmp_path / "abc", "md5") == "900150983cd24fb0d6963f7d28e17f72"
