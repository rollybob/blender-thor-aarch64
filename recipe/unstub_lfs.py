#!/usr/bin/env python3
"""Replace git-LFS pointer stubs inside an INSTALLED Blender tree with the real files.

Use this on a build or an extracted release when you have no source checkout (30-assets.sh
does the same job from a checkout). Each ~130-byte stub names its object by sha256 + size;
this asks Blender's LFS server for those objects, checks the sha256, and writes them in place.
Releases before 2026-11 (4.5.13, 5.2.2 r1/r2) shipped the File > New app templates as stubs:

    python3 unstub_lfs.py /path/to/blender-dir          # fix in place
    python3 unstub_lfs.py --check /path/to/blender-dir  # list stubs only, exit 1 if any

Python 3 standard library only. Writes nothing unless every fetched object verifies.
"""
import argparse, hashlib, json, os, sys, urllib.request

LFS_URL = "https://projects.blender.org/blender/blender.git/info/lfs"
STUB_HEADER = b"version https://git-lfs.github.com/spec/v1"
LFS_JSON = "application/vnd.git-lfs+json"


def find_stubs(root):
    stubs = []
    for d, _, files in os.walk(root):
        for name in files:
            path = os.path.join(d, name)
            if os.path.islink(path) or os.path.getsize(path) >= 1024:
                continue
            with open(path, "rb") as fh:
                data = fh.read()
            if not data.startswith(STUB_HEADER):
                continue
            fields = dict(line.split(" ", 1) for line in data.decode().splitlines() if " " in line)
            stubs.append((path, fields["oid"].split(":", 1)[1], int(fields["size"])))
    return sorted(stubs)


def fetch_all(stubs):
    objects = [{"oid": oid, "size": size} for _, oid, size in stubs]
    req = urllib.request.Request(
        LFS_URL + "/objects/batch",
        data=json.dumps({"operation": "download", "transfers": ["basic"], "objects": objects}).encode(),
        headers={"Accept": LFS_JSON, "Content-Type": LFS_JSON})
    with urllib.request.urlopen(req, timeout=60) as r:
        answer = json.load(r)
    blobs = {}
    for obj in answer["objects"]:
        if "error" in obj:
            sys.exit("LFS server error for %s: %s" % (obj["oid"], obj["error"]))
        dl = obj["actions"]["download"]
        with urllib.request.urlopen(urllib.request.Request(dl["href"], headers=dl.get("header", {})),
                                    timeout=300) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != obj["oid"] or len(data) != obj["size"]:
            sys.exit("downloaded object %s failed its sha256/size check" % obj["oid"])
        blobs[obj["oid"]] = data
    return blobs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("blender_dir", help="directory holding the blender binary (or any subtree)")
    ap.add_argument("--check", action="store_true", help="only list stubs; exit 1 if any")
    args = ap.parse_args()

    stubs = find_stubs(args.blender_dir)
    for path, oid, size in stubs:
        print("stub  %s  (%d bytes when real)" % (os.path.relpath(path, args.blender_dir), size))
    if not stubs:
        print("no LFS stubs found")
        return 0
    if args.check:
        return 1

    blobs = fetch_all(stubs)
    missing = [p for p, oid, _ in stubs if oid not in blobs]
    if missing:
        sys.exit("server did not return: %s" % ", ".join(missing))
    for path, oid, _ in stubs:
        with open(path, "wb") as fh:
            fh.write(blobs[oid])
        print("fixed %s" % os.path.relpath(path, args.blender_dir))
    print("fixed %d file(s)" % len(stubs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
