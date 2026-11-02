# App template (File > New) smoke test.
# Run: blender --background --factory-startup --python app_templates_test.py
# Goal: every bundled app template (2D Animation, Sculpting, Storyboarding, VFX, Video Editing)
# ships a REAL startup.blend and opens as its own setup. The template files are git-LFS-tracked:
# a build from a clone that skipped them carries ~130-byte LFS pointer stubs instead, and
# File > New > <template> then quietly falls back to the General startup file. So this test
# checks both the file itself and that loading it gives a different UI from General.
import bpy, os, sys

BLEND_MAGIC = (b"BLENDER", b"\x28\xb5\x2f\xfd")  # plain .blend / zstd-compressed .blend


def ui_signature():
    """What a template visibly changes: its workspaces and its objects."""
    return (tuple(sorted(w.name for w in bpy.data.workspaces)),
            tuple(sorted(o.name for o in bpy.data.objects)))


bpy.ops.wm.read_homefile(use_factory_startup=True)
general = ui_signature()
print("General: workspaces=%d objects=%d" % (len(general[0]), len(general[1])))

templates = []
for base in bpy.utils.app_template_paths():
    for name in sorted(os.listdir(base)):
        if os.path.isfile(os.path.join(base, name, "startup.blend")):
            templates.append((name, os.path.join(base, name, "startup.blend")))
if not templates:
    print("FAIL: no app templates found in", list(bpy.utils.app_template_paths()))
    sys.exit(2)

bad = []
for name, path in templates:
    with open(path, "rb") as fh:
        head = fh.read(64)
    if head.startswith(b"version https://git-lfs"):
        print("%-14s FAIL: git-LFS pointer stub (%d bytes), not a .blend" % (name, os.path.getsize(path)))
        bad.append(name)
        continue
    if not head.startswith(BLEND_MAGIC):
        print("%-14s FAIL: not a .blend file (header %r)" % (name, head[:8]))
        bad.append(name)
        continue
    try:
        bpy.ops.wm.read_homefile(app_template=name)
    except Exception as e:
        print("%-14s FAIL: read_homefile raised %r" % (name, e))
        bad.append(name)
        continue
    sig = ui_signature()
    if sig == general:
        print("%-14s FAIL: loaded the General startup file instead of the template" % name)
        bad.append(name)
        continue
    print("%-14s ok   %6d bytes  workspaces: %s" % (name, os.path.getsize(path), ", ".join(sig[0])))

print("templates checked: %d, failed: %d" % (len(templates), len(bad)))
if bad:
    print("RESULT: FAIL (%s)" % ", ".join(bad))
    sys.exit(1)
print("RESULT: OK")
