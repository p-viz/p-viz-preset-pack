# project-viz Preset Pack

A curated collection of verified, GPU-compatible visualizer shader presets for the **project-viz** ecosystem ([t-viz](https://github.com/p-viz/t-viz), [g-viz](https://github.com/p-viz/g-viz), and [l-viz](https://github.com/p-viz/l-viz)).

Every preset in this pack has been validated through the `l-viz` WebGPU compilation and rendering pipeline against the unified Render Contract.

---

## Preset Collections

| Format | Directory | Count | Description |
| :--- | :--- | :--- | :--- |
| **MilkDrop** | [`milkdrop/`](milkdrop/) | **9,713** | Classic and community Winamp / projectM MilkDrop presets (`.milk`) with per-frame, per-pixel, custom shapes, custom waves, and HLSL warp/composite shaders |
| **ISF** | [`isf/`](isf/) | **395** | Interactive Shader Format visualizers as `.zip` archives (`.fs` + optional `.vs` and assets) with metadata, multi-pass buffers, and audio-reactive uniforms |
| **Shadertoy** | [`shadertoy/`](shadertoy/) | **351** | Curated Shadertoy GLSL presets as `.zip` archives (`.json` + media) supporting multi-pass buffer chains (Buffers A–D), audio inputs, and texture channels |

**Total verified presets:** **10,459**

---

## Usage

### With `t-viz` (Terminal Audio Visualizer)

```bash
# Load entire preset pack (shuffles across all formats)
t-viz --media ~/music/track.mp3 --preset /path/to/p-viz-preset-pack

# Load a specific category (e.g. MilkDrop only)
t-viz --media ~/music/track.mp3 --preset /path/to/p-viz-preset-pack/milkdrop

# Load a single preset file
t-viz --media ~/music/track.mp3 --preset "/path/to/p-viz-preset-pack/milkdrop/Geiss - Reaction Diffusion 3.milk"
```

### With `g-viz` (GUI Audio Visualizer)

Point `g-viz` to the preset pack directory in your settings configuration or supply `--preset /path/to/p-viz-preset-pack` at launch.

---

## Compatibility & Validation

All presets in this pack are tested to ensure:
- **WGSL Transpilation**: HLSL, GLSL, and EEL2 equations are transpiled to WebGPU Shading Language (WGSL) via `l-viz`.
- **Naga Validation**: 100% strict WGSL validation without shader compilation errors.
- **Render Contract Adherence**: Full compatibility with the frozen render contract binding layout (audio FFT uniforms, feedback textures, multi-pass channels, and dynamic geometry streams).

Regression baselines and a content manifest live in [`validation/`](validation/) — see [validation/README.md](validation/README.md) for the baseline schema, regeneration commands, and the promote-from-debugging diff policy. Verify pack integrity with `python3 validation/manifest.py verify` (strict two-way cross-platform check) or `sha256sum -c validation/manifest.sha256`.

---

## Support

If you enjoy the **p-viz** ecosystem and would like to support ongoing development:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/W8X72CBCCI)

---

## License & Attribution

This repository is distributed under the [MIT License](LICENSE).

Third-party shader presets included in this repository are obtained untouched from their original sources and provided as-is. These presets were created by their respective community authors and may be subject to individual license terms (such as Creative Commons, public domain, or permissive open-source licenses). Please refer to the headers and comments within individual preset files for author credits, original source links, and specific licensing terms.

---

## Photosensitive Seizure Warning

**WARNING: Photosensitive Visual Effects**
This repository contains shaders and presets that generate rapidly flashing lights, intense color cycling, and high-contrast geometric animations. Exposure to these patterns may trigger seizures or disorientation in individuals with photosensitive epilepsy or other sensitivities. Viewer discretion is advised.
