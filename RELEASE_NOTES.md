# blender-5.2.6-thor-aarch64-cuda13 (unofficial community build)

**Blender 5.2.6 LTS for Jetson AGX Thor.** Same feature set and the same 11 patches as the 5.2.2 r3 build,
moved up to upstream's latest 5.2 LTS corrective release.

## What's new since 5.2.2 r3
- **Everything upstream fixed in 5.2.3, 5.2.4, 5.2.5 and 5.2.6** - 299 commits, nearly all bug fixes. Some that
  matter for GPU rendering on Thor:
  - Materials rendering black with persistent data (#166795)
  - Crashes when changing denoisers (#166217), and with path guiding + SSS (#165564)
  - Geometry-nodes instances on empties getting jumbled (#165276)
  - Several Cycles texture-cache race conditions and wrong-tile bugs
  - Texture paint crashes on the Vulkan backend (#163193)
  - Out-of-bounds reads/writes when opening corrupt .blend and .ply files
- Bundled brotli 1.0.10, pip 26.2.2 and certifi 2026.10.19, matching upstream 5.2.6. The other bundled
  libraries are the same builds as in 5.2.2 r3 (upstream did not change their versions).
- The fallback `kernel_sm_110.cubin.zst.stock` is now the 5.2.6 kernel with upstream's launch bounds.

Carried over from 5.2.2 r2/r3: the GPU instancing fix (PATCHES/0009), tuned sm_110 Cycles kernels
(PATCHES/0010 + 0011), jemalloc instead of oneTBB's malloc proxy, and working File > New templates.

## Tested configuration
Jetson AGX Thor, JetPack 7 / L4T R38.4.0, Ubuntu 24.04, aarch64, CUDA 13.0, driver 580.xx.
Other sm_90+ CUDA-13 aarch64 hosts should work (kernels ship compute_90 PTX too) but are unverified.
**Not for Jetson Orin (sm_87)** or x86_64.

## What works (each one checked at runtime on the tarball in this release)
- Cycles GPU (CUDA) - native sm_110 cubin; instanced objects (linked duplicates, motion blur, SSS) match the CPU.
- OpenImageDenoise on the GPU (Device: NVIDIA Thor / Type: CUDA).
- OSL (Open Shading Language) - CPU.
- EEVEE, headless, on both the OpenGL and Vulkan backends.
- File > New app templates - 2D Animation, Sculpting, Storyboarding, VFX, Video Editing.

Not re-measured for this release: the speedup figures for the tuned kernels (Open Data +30% total) come from 5.2.2.

## Install / run
Requires JetPack 7 / CUDA 13 driver (580+) on the target; NVIDIA libraries are not bundled.
```
sha256sum -c SHA256SUMS
mkdir blender-5.2.6 && zstd -dc blender-5.2.6-thor-aarch64-cuda13.tar.zst | tar x -C blender-5.2.6
./blender-5.2.6/blender
```
Settings and add-ons are shared with 5.2.2 (same `~/.config/blender/5.2` folder).
Verify GPU rendering with the scripts in the repo's `verify/` (see README).

## Corresponding source (GPL)
Blender is GPL. The corresponding source for this binary is upstream tag **v5.2.6** plus the patches in this
repo's `PATCHES/` (8 small build-system fixes + 0009 bug fix + 0010/0011 Cycles tuning). Dependency licenses are
in `licenses/`. Not affiliated with or endorsed by the Blender Foundation.

## Build it yourself
See `README.md` + `recipe/`. Blender 5.2 requires **GCC 14**. This build reused the dependency stack from 5.2.2 with
the three updated packages above swapped in; the full from-scratch dependency build was last validated on 5.2.2.
