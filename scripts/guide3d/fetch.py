"""Stage only the named MIT-licensed FBX and texture maps in a local build directory."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Avatars/Adults/Female_Adult_01/"
FILES = {
    "Female_Adult_01_facial.fbx": "2e6ba71fb83a6899e3d4dd35da07fb5b078eef0c4d593f73d70cfc05dc4644cb",
    "f001_body_color.tga": "c038b01c5d05831c3f4e8c6daa18394e8a4851372acd3fcbdf30e7ee53c56cae",
    "f001_body_normal.tga": "86b9b5a5aa73bd97244b35f97f3799c31b3db70426d7d607cbdc2dd271ace346",
    "f001_head_color.tga": "0d3153c59c54908d5f5194ffe3a7d882351f0dd74f9ef44ab3a2f164a3bf9d8e",
    "f001_head_normal.tga": "522f3372283ea4161ed56d85471be15e02628df73a966447e4456bc169d310b2",
    "f001_opacity_color.tga": "12c9c366814e665687fe64056421213686b50a972a5ad47295f247d6a8ff7369",
}
for leaf, digest in FILES.items():
    path = Path(leaf)
    url = BASE + ("Export/" if leaf.endswith(".fbx") else "Textures/") + leaf
    data = path.read_bytes() if path.exists() else urlopen(url, timeout=60).read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Digest mismatch: " + leaf)
    if not path.exists():
        path.write_bytes(data)
    print(leaf, "OK")
