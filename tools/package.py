"""Create the Update Control .mpe1 from packaging/indexed.xml.

The file list comes from the MpeCore-regenerated description, so the serialized
UniqueFileList and the payload always agree.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_XML = os.path.join(ROOT, "packaging", "indexed.xml")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=os.path.join(ROOT, "dist", "UpdateControl-1.9.1.999-MP139.mpe1"))
    args = parser.parse_args()

    root = ET.parse(DEFAULT_XML).getroot()
    entries = root.findall("./Groups/Items/GroupItem/Files/Items/FileItem")
    indexed = root.findall("./UniqueFileList/Items/FileItem")
    if len(entries) != len(indexed):
        raise SystemExit(f"group entries {len(entries)} != indexed {len(indexed)}")

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    written = 0
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            local = entry.findtext("LocalFileName") or ""
            source = os.path.join(ROOT, local.replace("/", os.sep))
            if not os.path.isfile(source):
                raise SystemExit(f"missing payload file: {local}")
            name = (entry.findtext("ZipFileName") or "").replace("\\", "/")
            archive.writestr(name, open(source, "rb").read())
            written += 1
        archive.writestr("MediaPortalExtension.xml", ET.tostring(root, encoding="utf-8", xml_declaration=True))

    with zipfile.ZipFile(args.output) as archive:
        if len(archive.namelist()) != written + 1:
            raise SystemExit("zip entry count mismatch")

    digest = hashlib.sha256(open(args.output, "rb").read()).hexdigest()
    with open(args.output + ".sha256", "w", encoding="utf-8") as fh:
        fh.write(f"{digest}  {os.path.basename(args.output)}\n")
    print(f"{written} payload files -> {os.path.basename(args.output)} ({os.path.getsize(args.output)} bytes)")
    print("SHA256", digest)


if __name__ == "__main__":
    main()
