"""Build and verify the static Pages or Cloudflare site, using only Python 3."""
import argparse
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
source = root / "public"
output = root / "dist"
prefix = "/grids-site"
download = "/downloads/Grids-1.0.25-27.dmg"
update_archive = "/downloads/Grids-1.0.25-27.zip"
origin = "https://grids.kenpopeye.ccwu.cc"
digest = "a1cfffc3721d500a63697b15ff2c4f500832c627259d32e1867fb7b9b19cada0"
zip_digest = "a62d973bbe46be22d52bdb87e4d114faefbec8c127b1f4d5f8d23894fdd9684f"
windows_download = "/downloads/Grids-1.0.18-windows-x64-setup.exe"
windows_digest = "c1d9b0b51d7eed0018ae1f1972e414b547c1a98382e47e314c08b13ea0aa8299"
windows_source = "https://grids-win-updates.sznust.workers.dev/" + Path(windows_download).name
testflight = "https://testflight.apple.com/join/ngB1VVEm"
installers = (download, windows_download)
parser = argparse.ArgumentParser()
parser.add_argument("--cloudflare", action="store_true", help="Build at the domain root with the verified DMG")
parser.add_argument("--dmg", type=Path, help="Local copy of the notarized DMG for Cloudflare")
parser.add_argument("--zip", type=Path, help="Local copy of the notarized Sparkle ZIP for Cloudflare")
parser.add_argument("--windows", type=Path, help="Local copy of the released Windows x64 installer")
parser.add_argument("--previous-dir", type=Path, help="Verified copies of the previous release for existing links")
args = parser.parse_args()


def require(condition, msg):
    if not condition:
        raise SystemExit(msg)


def asset_url(match):
    value = match.group(2)
    target = origin + value if value in installers else prefix + value
    return f'{match.group(1)}="{target}"'


class CheckPage(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.downloads = set()
        self.has_beta = False
        self.ids = set()
        self.labels = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            require(a["id"] not in self.ids, f"Duplicate ID in {self.path}")
            self.ids.add(a["id"])
        if tag == "label":
            self.labels.add(a.get("for"))
        if tag == "img":
            require(a.get("alt") and "width" in a and "height" in a or a["src"].endswith("grids.png"),
                    f"Missing image description or dimensions in {self.path}")
        if tag == "a":
            if a.get("href") == testflight and "download" not in a:
                self.has_beta = True
            if "download" in a:
                self.downloads.add(a.get("href"))
        for key in ("href", "src"):
            if key not in a:
                continue
            url = urlsplit(a[key])
            if url.scheme in ("mailto", "https"):
                continue
            base = "/" if args.cloudflare else prefix + "/"
            require(url.path.startswith(base), f"Wrong base in {self.path} → {a[key]}")
            target = output / url.path[len(base):]
            if target.is_dir():
                target /= "index.html"
            require(target.is_file(), f"Missing file {target}")
            if url.fragment:
                require(f'id="{url.fragment}"' in target.read_text(), f"Missing fragment in {a[key]}")


if output.exists():
    shutil.rmtree(output)
shutil.copytree(source, output, ignore=shutil.ignore_patterns("downloads", ".DS_Store"))
if args.cloudflare:
    if args.dmg:
        installer = args.dmg.read_bytes()
    else:
        with urlopen(origin + download, timeout=60) as response:
            installer = response.read()
    require(sha256(installer).hexdigest() == digest, "Incorrect installer SHA-256")
    target = output / download[1:]
    target.parent.mkdir()
    target.write_bytes(installer)
    if args.zip:
        archive = args.zip.read_bytes()
    else:
        with urlopen(origin + update_archive, timeout=60) as response:
            archive = response.read()
    require(sha256(archive).hexdigest() == zip_digest, "Incorrect update archive SHA-256")
    (output / update_archive[1:]).write_bytes(archive)
    if args.windows:
        windows = args.windows.read_bytes()
    else:
        with urlopen(windows_source, timeout=60) as response:
            windows = response.read()
    require(sha256(windows).hexdigest() == windows_digest, "Incorrect Windows installer SHA-256")
    (output / windows_download[1:]).write_bytes(windows)
    # Keep the last signed feed and any in-flight downloads working during rollout.
    previous = {
        "Grids-1.0.24-26.dmg": "f7ce2b1bc715312f351efa7dcf61228253a17f740a8bb0537a39e0263ebf40c5",
        "Grids-1.0.24-26.zip": "139578dfe14e1b8f08a3acb01d8142d2e60fbf58ce5f639b5ef258a94bf57955",
        "Grids-1.0.23-25.dmg": "caec835c4c3de932e13ad67e661dab107c9472c8cdef4db1e33103c03eb2f345",
        "Grids-1.0.23-25.zip": "8ce9907bf3ff328bd51069a84256ade7ffc33e4cdcb2d3d9f5809a3e931756e5",
        "Grids-1.0.22-24.dmg": "58e81d2ee3bcbe45e34d6c081cb21e76650200412fd3712988a4fad2e5b50588",
        "Grids-1.0.22-24.zip": "718190b2348069ec5fc188a060dd33e3a706780ba37563225e5002bb626c8d44",
        "Grids-1.0.21-23.dmg": "8c90550c5d12b4da2b450da040a1310cdc05dc3425690c45427ed1b0eba8506d",
        "Grids-1.0.21-23.zip": "787dbf01891301490b3421bf5b5c0b9c6ffec7ea90e86e9f87c471640a6bf3ec",
        "Grids-1.0.20-22.dmg": "80edc18bd32e5cd71707b57cfc52dc346444626b0c064fd83a68d7aeb24290b7",
        "Grids-1.0.20-22.zip": "cf720ed10f631887dd761e0d9eba6559e009827d377bc5ed085bffae14cc2b6b",
        "Grids-1.0.17-windows-x64-setup.exe": "0ee4450bb14a12796697d0b9f7b08a1635f5be93ee29546adb3d9c544731db9a",
        "Grids-1.0.18-20.dmg": "c2658a5082f68707794a3668b9e4141475970ce25c518a1cc2ed66cb378218fb",
        "Grids-1.0.18-20.zip": "708893c15f2af0279921f7019c851617ed97b2403ca386aea91860f47002b7cb",
        "Grids-1.0.17-19.dmg": "f3e8f06cc314bdd5e7970d9b153058647a076e8db1afbf66fb889e58b2648588",
        "Grids-1.0.17-19.zip": "07603005972790b7b366da5f8ee80dd4310a9b22794d43d4cc9521c47dfbc8db",
        "Grids-1.0.16-18.dmg": "c1b1d49af3a92c6ee491df08a24754135b3eb03aef0fdc8fe1fdbec7fc645935",
        "Grids-1.0.16-18.zip": "3f9941a9fed516e6b707f9a3c2cefd7177f87a7a12d217f41ff8139587304579",
        "Grids-1.0.15-17.dmg": "e0791c3c7f8a79b75efdcf488630440ea852bea84996cacc8b8591ed398eac97",
        "Grids-1.0.15-17.zip": "c56d59fb4271246a5b7448e782446c8db6d6bc78f49cac5f978a19890ee5076b",
        "Grids-1.0.14-16.dmg": "a7039b01f27fca8dcd48fe65441fc58539c49e0d0f89ca50c1d492db61db1f01",
        "Grids-1.0.14-16.zip": "246302a5da4cca62615e9a496f0ad8393359d3746d8a9436e472c98d8f5d064f",
        "Grids-1.0.13-15.dmg": "3036d455935a1f5c2ec70585a91dc55962101843f46a1790789b53878a2f1798",
        "Grids-1.0.13-15.zip": "e9b565ff92efea8dbdaf3e8f54936221805b5ab361fb8e4e63b015a04e7f5cdd",
        "Grids-1.0.12-14.dmg": "e3d0a9efd78ec89fb7594c2ba73d6a59d31638d036c74cc0b595a00a06bd9452",
        "Grids-1.0.12-14.zip": "93125e2c21264f9bfbd6338336af84722d4c01486e85121d92205a85f89c1992",
        "Grids-1.0.11-13.dmg": "c9fbc940481c554f4215e2b6ad5155a1abf39c2cff20e2ea3b0c8211b6f61ef9",
        "Grids-1.0.11-13.zip": "3b4f9753f88741f07451609b2980b66747c3759bc59e1fa22909a61ff0504ca8",
        "Grids-1.0.3-4.dmg": "0fa10fb0f57d8ae5cef154f83479f838a829619e4d7308177ea39a7bd4732feb",
        "Grids-1.0.3-4.zip": "dd34ded362a3153017ef446276e5afb63e36cecc2496436bcd1bb61a0997245a",
    }
    for filename, expected in previous.items():
        if args.previous_dir:
            content = (args.previous_dir / filename).read_bytes()
        else:
            with urlopen(origin + "/downloads/" + filename, timeout=60) as response:
                content = response.read()
        require(sha256(content).hexdigest() == expected, f"Wrong digest for {filename}")
        (output / "downloads" / filename).write_bytes(content)
else:
    (output / "_headers").unlink()
    (output / ".nojekyll").touch()
    for page in output.rglob("*.html"):
        page.write_text(re.sub(r'(href|src)="(/[^"]*)"', asset_url, page.read_text()))

for route in ["", "zh", "en", "zh/privacy", "en/privacy", "zh/support", "en/support"]:
    page = output / route / "index.html"
    check = CheckPage(page)
    check.feed(page.read_text())
    check.close()
    require(check.labels <= check.ids, f"Broken image selector in {page}")
    if route.endswith("/support"):
        require(check.has_beta and windows_digest in page.read_text(), f"Check installer instructions in {page}")
    if route in ("", "zh", "en"):
        expected = {url if args.cloudflare else origin + url for url in installers}
        require(check.downloads == expected and check.has_beta, f"Invalid download controls in {page}")
        for url in installers:
            version = Path(url).name.split("-")[1]
            label = f"<small>{version} · {Path(url).suffix[1:].upper()} · "
            require(label in page.read_text(), f"Missing or stale download version in {page}")
        require(check.labels == {"show-weibo", "show-xiaohongshu", "show-threads"}, "Missing screenshot")
require((output / "index.html").read_bytes() == (output / "en/index.html").read_bytes(), "English pages differ")
print("Checked all seven pages, navigation, screenshots and download controls.")
