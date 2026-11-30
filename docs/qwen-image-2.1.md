# Qwen Image 2.1

[中文](qwen-image-2.1.zh-CN.md) · [Index](../README.md)

How to use **Qwen Image 2.1**. Generation 1 is [Qwen Image](qwen-image.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## Files

| Plug | Use | Do not use |
| --- | --- | --- |
| `model` | Qwen Image 2.1 UNet | Generation 1 |
| `vae` | 2.1 VAE: 64 channels, edges divide by 16 | Gen1 16-channel VAE |
| CLIP file | Qwen3-VL-8B weights | Qwen2.5-VL 7B (gen1), Qwen3-4B (Z-Image) |

The node does not look at file names. Both Qwen generations share one CLIP type on the dropdown; the weights decide. Leave that dropdown and the latent dropdown alone. OdinSamKit hides them.

2.1 expects a text width of 4096. A gen1 CLIP at 3584 stops before any image is produced. The error prints both numbers.

## What you can do

1. **Text to image.** Process type `文本`. Canvas is the panel width and height.
2. **Text plus up to three references.** Process type `Qwen2.1视觉`. Output size follows the first image, scaled to about 1024 on the long side and snapped to a multiple of 32. The panel size is ignored. OdinSamKit hides width and height in this mode.

Not available: classic img2img, denoise strength, masks. `Qwen视觉` is the gen1 mode and errors here.

## Text to image

![Text-to-image wiring](images/wire-text.jpg)

1. Connect the 2.1 UNet and the 2.1 VAE.
2. Pick a Qwen3-VL-8B CLIP file.
3. Process type **文本**.
4. Fill prompts, size, steps, and cfg. Preview the image.

The size widgets step by 8, but this latent aligns to 16. 776 becomes 768. Type multiples of 16.

| Weights | Steps and cfg |
| --- | --- |
| 2.1 Turbo or another distilled build | Keep the defaults: 4 steps, cfg 1 |
| Any other 2.1 | Raise steps and set cfg above 1 |

The node cannot tell a Turbo file from a base file. At cfg 1 the negative prompt barely applies. That is normal for Turbo.

## Text plus references

Set process type to **Qwen2.1视觉**.

![2.1 references: 图像, 图像2, 图像3, process type Qwen2.1视觉, size follows the first image](images/wire-qwen21-vision.jpg)

1. Connect at least `image`. Optional second and third images go to `image2` and `image3`.
2. No image at all is an error.
3. Each image is scaled to about 1024² with edges multiple of 32. Transparency is flattened onto white for the text encoder. The VAE keeps the original channels.
4. Output width and height are the scaled first image, not the panel, and not image 2 or 3.
5. With KIT, this process type shows the three image inputs and hides width and height. Without KIT the size widgets remain on screen and are still ignored.
6. Prompt order follows `image`, `image2`, `image3`.

## External conditioning

![External conditioning](images/wire-external.jpg)

- One side only: that side is kept. The other side is encoded here, so the references must still be connected, and they are written only into the encoded side.
- Both sides: CLIP is not loaded and references are not read. Images can be left empty. Canvas returns to the panel size.

## Other widgets

| Widget | Use |
| --- | --- |
| Second text encoder | Ignored |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored. 64 channels, divide by 16 |

## When it fails

| What you see | What to change |
| --- | --- |
| `normalized_shape=4096` but the tensor is 3584 | CLIP is gen1. Use Qwen3-VL-8B weights |
| VAE is not 64 channels or downscale is not 16 | Use the 2.1 VAE |
| `Qwen视觉` is not supported | Use `文本` or `Qwen2.1视觉` |
| Output size ignores the panel | Expected in reference mode |
| Dropdown edits do nothing | Expected for CLIP type and latent kind |
