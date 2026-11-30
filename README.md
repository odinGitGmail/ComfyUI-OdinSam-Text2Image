<div align="center">
  <h1>Text2Image</h1>
  <p>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
    <a href="pyproject.toml"><img alt="Version" src="https://img.shields.io/badge/version-0.2.0-blue.svg"></a>
    <a href="https://github.com/comfyanonymous/ComfyUI"><img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-Custom%20Node-00b894.svg"></a>
    <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-%3E%3D3.9-3776AB.svg"></a>
    <a href="https://registry.comfy.org"><img alt="Registry" src="https://img.shields.io/badge/Registry-odinsam--text2image-6c5ce7.svg"></a>
  </p>
  <p>
    <a href="README.md">English</a> ·
    <a href="README.zh-CN.md">中文</a>
  </p>
  <p>
    Integrated <b>ComfyUI text-to-image</b> node: loads CLIP internally,
    supports text / Qwen-vision / Z-Image-vision / Flux-vision conditioning,
    takes external <code>MODEL</code> + <code>VAE</code>, outputs <code>IMAGE</code> for preview.
  </p>
  <p>
    <b>Node:</b> <code>Text2Image</code> /
    文生图整合 (OdinSam)<br>
    <b>Category:</b> <code>OdinSam/Text2Image</code> ·
    <b>Registry:</b> <code>odinsam-text2image</code>
  </p>
  <p>
    <img src="docs/images/node.png" alt="Text2Image node" width="420">
  </p>
</div>

## Guides by model

The tables below are an index. Wiring, text-to-image, reference images, and sampling live in one page per model.

| Model | English | 中文 |
| --- | --- | --- |
| Qwen Image gen1 | [Guide](docs/qwen-image.md) | [用法](docs/qwen-image.zh-CN.md) |
| Qwen Image 2.1 | [Guide](docs/qwen-image-2.1.md) | [用法](docs/qwen-image-2.1.zh-CN.md) |
| Flux.1 Dev / Schnell | [Guide](docs/flux-1.md) | [用法](docs/flux-1.zh-CN.md) |
| Flux 2 and Flux 3 | [Guide](docs/flux-2-and-3.md) | [用法](docs/flux-2-and-3.zh-CN.md) |
| Z-Image | [Guide](docs/z-image.md) | [用法](docs/z-image.zh-CN.md) |
| Z-Image pixel space | [Guide](docs/z-image-pixel.md) | [用法](docs/z-image-pixel.zh-CN.md) |

## Features

- Internal CLIP: pick the CLIP file only. Clip type follows the connected model; the `clip_type` dropdown is ignored
- Process: `文本` (default) / `Qwen视觉` / `Qwen2.1视觉` / `ZImage视觉` / `Flux视觉`
- Optional `image` / `image2` / `image3` / `image_encoder` (`CLIP_VISION`; used by Z-Image vision). `Flux视觉` uses up to three images
- Z-Image T2I uses text. Pixel-space Z-Image uses the same text path and returns the sample as an image, without a VAE
- AuraFlow is not supported. Connecting it to `model` errors as outside the support table; use the official nodes
- Qwen Image 2.1 T2I: a Qwen3-VL-8B file. `Qwen2.1视觉` sizes the empty latent from the first reference image
- Flux.1 needs a second text encoder (roles come from weights, not filenames). Flux 2 / 3 stay single-file. `Flux视觉` attaches up to three VAE references; canvas size stays the panel width and height
- Optional external `CONDITIONING` bypasses internal encode per side
- Sampler params stay manual. Defaults are 4 steps, cfg 1, euler, simple, which fit Qwen Image 2.1 Turbo-class models only. The node does not change steps or cfg when the model changes. Qwen Image gen1 usually needs more steps and a higher cfg; the negative prompt only matters when cfg is above 1. Flux.1 Dev usually needs more steps while cfg often stays 1. Schnell can keep 4 steps and cfg 1
- Latent follows the connected model via the support table (Qwen / Z-Image / Flux.1: 16-ch ÷8; Qwen Image 2.1: 64-ch ÷16; Flux 2 / 3: 128-ch ÷16; pixel-space Z-Image: 3-ch at full resolution). The old dropdown remains so saved workflows keep their widget order.
- Output: `IMAGE`
- Optional **OdinSamKit** UI: sections, labels, visibility

## OdinSamKit

**Business logic does not require KIT.** Without it the node still runs.

| Item | Requirement |
|------|-------------|
| **Minimum KIT version** | **OdinSamKit ≥ 0.2.0** |
| Check | Browser console: `window.OdinSamKit.version` |
| Relationship | **Weak / optional enhancement** |

Embedded config includes `labels`, sections (`CLIP` / `提示词` / `模型`), and visibility (image-related inputs when process type is not text). You do not need to bump the minimum for every kit patch.

## Install

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/odinGitGmail/ComfyUI-OdinSam-Text2Image.git Text2Image
# optional UI kit
git clone <OdinSamKit-repo> OdinSamKit
```

Restart ComfyUI. Node: **文生图整合 (OdinSam)** under `OdinSam/Text2Image`.

Or install via Comfy Registry / Manager: **`odinsam-text2image`**.

## License

MIT
