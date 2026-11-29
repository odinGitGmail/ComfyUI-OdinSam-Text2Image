# Text2Image (OdinSam)

Integrated **ComfyUI text-to-image** node: loads CLIP internally, supports text / Qwen-vision conditioning, takes external `MODEL` + `VAE`, outputs `IMAGE` for preview.

Optional UI enhancement via **[OdinSamKit](../OdinSamKit)** (**minimum ≥ 0.2.0**; soft dependency; newer 0.2.x patches are fine if compatible).

[中文说明](./README.zh-CN.md)

---

## Install

```bash
cd ComfyUI/custom_nodes
git clone <this-repo> Text2Image
# optional UI kit
git clone <OdinSamKit-repo> OdinSamKit
```

Restart ComfyUI. Node: **文生图整合 (OdinSam)** under `OdinSam/Text2Image`.

---

## v0.1 features

- Internal CLIP: `clip_name` + `clip_type`
- Process: `文本` (default) / `Qwen视觉` / `ZImage视觉` / `Flux视觉` (Flux not implemented — use external conditioning)
- Optional `image` / `image2` / `image3` / `image_encoder` (`CLIP_VISION`); Z-Image T2I: `lumina2` + text + `sd3_qwen`; **AuraFlow stays external**
- Optional external `CONDITIONING` bypasses internal encode per side
- KSampler-Advanced-like params (defaults: 4 steps, cfg 1, euler, simple)
- Latent: `sd3_qwen` (16-ch, default) or `sd` (4-ch)
- Output: `IMAGE`

---

## OdinSamKit

**Minimum: OdinSamKit ≥ 0.2.0** (sections / visibility / static `labels`). You do not need to bump this for every kit patch release.

Embedded config includes `labels` (Chinese UI names), sections (`CLIP` / `提示词` / `模型`), and visibility (`image` when process type is not text). Without the kit, the node still runs.

---

## License

MIT
