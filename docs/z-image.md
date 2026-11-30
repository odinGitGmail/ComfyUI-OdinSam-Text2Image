# Z-Image

[中文](z-image.zh-CN.md) · [Index](../README.md)

Regular **Z-Image**, both Base and Turbo. Pixel-space Z-Image is [a different page](z-image-pixel.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## Files

| Plug | Use | Do not use |
| --- | --- | --- |
| `model` | A regular Z-Image UNet, Base or Turbo | Pixel-space Z-Image |
| `vae` | 16 channels, edges divide by 8. Same latent class as Flux.1 | 64-channel or 128-channel VAEs |
| CLIP file | Qwen3-4B weights | Do not pair this file with a Flux model. Flux loads it as Klein |

The node does not look at file names. Z-Image loads this CLIP its own way. Leave the CLIP-type dropdown alone. OdinSamKit hides that dropdown and the latent dropdown.

Base and Turbo are the same path here. Only your steps and cfg change.

## What you can do

1. **Text to image.** Process type `文本`. Panel size, aligned to 8.
2. **Text plus up to three references.** Process type `ZImage视觉`, optional CLIP vision encoder. Canvas stays the panel size.

Not available: classic img2img, denoise, masks. A pixel-space checkpoint is the other document.

## Text to image

![Text-to-image wiring](images/wire-text.jpg)

1. Connect the Z-Image UNet and the 16-channel VAE.
2. Pick a Qwen3-4B CLIP file. Ignore the second encoder.
3. Process type **文本**.
4. Fill the prompt and size. Preview the image.

| Weights | Start from |
| --- | --- |
| Turbo or another distilled build | 8 to 10 steps, cfg 1. The default of 4 can be short |
| Base | More steps, cfg above 1, or the negative prompt stays weak |

The node does not detect Base versus Turbo and will not edit these values.

## Text plus references

Set process type to **ZImage视觉**.

![Z-Image references: three images plus optional CLIP视觉编码器, process type ZImage视觉](images/wire-zimage-vision.jpg)

1. Connect at least `image`. Optional `image2` and `image3`.
2. A CLIP vision model is optional on `image_encoder`. With KIT that input appears only for this process type.
3. When the vision encoder is connected, each image goes through it and is also VAE-encoded as a reference latent.
4. References scale to about 1024², aligned to 8. Output size is still the panel.
5. No image is an error.
6. Image order is `image`, `image2`, `image3`.

## External conditioning

![External conditioning](images/wire-external.jpg)

- Both sides: CLIP is not loaded. References and the vision encoder are not read. Canvas is the panel.
- One side: the other side is encoded here. References are written only into that encoded side.

## Other widgets

| Widget | Use |
| --- | --- |
| Second text encoder | Ignored |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored. 16 channels, divide by 8 |

## When it fails

| What you see | What to change |
| --- | --- |
| Conditioning width does not match | CLIP is not Qwen3-4B weights, or the UNet is another family |
| VAE is not 16 channels | Use a 16-channel, divide-by-8 VAE |
| Qwen or Flux process types error | Use `文本` or `ZImage视觉` |
| Pixel model rejects `ZImage视觉` | Switch to the pixel-space page and use `文本` |
| Base looks dull and the negative does nothing | More steps, cfg above 1 |
