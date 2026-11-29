from pathlib import Path
from urllib.request import urlopen
from hashlib import md5, sha256

URL = "https://ndownloader.figshare.com/files/28166295"
target = Path("data/behavior/raw/covid19_japan.xlsx")
with urlopen(URL, timeout=120) as response:
    raw = response.read()
assert len(raw) == 731879
assert md5(raw).hexdigest() == "3d748da9f7ae0fa67402ac38aa96246d"
assert sha256(raw).hexdigest() == "d89ba8080b798d26c3eb7a189d76453713c8cddea2e7612395e78a0320194f61"
target.parent.mkdir(parents=True, exist_ok=True)
if target.exists():
    assert target.read_bytes() == raw
else:
    with target.open("xb") as f:
        f.write(raw)
print(target, sha256(raw).hexdigest())
