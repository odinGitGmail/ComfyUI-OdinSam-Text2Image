# Qwen Image (generation 1)

[中文](qwen-image.zh-CN.md) · [Index](../README.md)

How to use the **文生图整合** node with **Qwen Image generation 1**. Qwen Image 2.1 is a different page: [Qwen Image 2.1](qwen-image-2.1.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## Files

| Plug | Use | Do not use |
| --- | --- | --- |
| `model` | Qwen Image gen1 UNet | Qwen Image 2.1, Flux, Z-Image |
| `vae` | Gen1 VAE: 16 channels, edges divide by 8 | The 2.1 VAE (64 channels) |
| CLIP file | The gen1 text encoder, Qwen2.5-VL 7B weights | Qwen3-VL-8B (that is 2.1), Qwen3-4B (that is Z-Image) |

The node does not look at file names. Renamed files still work when the weights match. Leave the CLIP-type and empty-latent dropdowns alone. With OdinSamKit those two widgets are hidden.

A mismatch fails with the actual tensor size and the size this model needs. Swap the file. Do not try to fix it from the dropdown.

## What you can do

1. **Text to image.** Process type `文本`. Canvas is the width and height on the node.
2. **Text plus one reference.** Process type `Qwen视觉`, image on `image`. The picture guides the model. Canvas size stays the panel width and height.

Not available:

- No classic img2img. There is no denoise strength and the picture is not the starting latent.
- No mask, no inpaint.
- `image2` and `image3` are ignored.
- `Qwen2.1视觉` errors on this model.

## Text to image

![Text-to-image wiring](images/wire-text.jpg)

1. Load the gen1 UNet into `model`.
2. Load the gen1 VAE into `vae`. It is actually used to decode.
3. Pick the CLIP file. Do not change the CLIP type.
4. Set process type to **文本**.
5. Fill the positive prompt. Put things to avoid in the negative prompt.
6. Set size, steps, cfg, sampler, scheduler, and seed.
7. Preview the image output.

| Widget | Start from | Why |
| --- | --- | --- |
| Width × height | 768 × 1376, or your own | The widget steps by 8, and this latent also aligns to 8 |
| Steps | 20 or more | The default of 4 is for Qwen 2.1 Turbo and looks soft here |
| cfg | Above 1, try 4 | At cfg 1 the negative prompt barely applies |
| Sampler / scheduler | euler / simple | Defaults |
| Batch | 1 | Raise it only if you want more images and have the memory |

The node will not change steps or cfg when this model is connected.

## Text plus one reference

Set process type to **Qwen视觉**.

![Reference wiring. This model uses only the first image input](images/wire-refs.jpg)

1. Keep the same model, VAE, and CLIP.
2. Load one image into `image`.
3. Running with no image errors.
4. Write the prompt as the change you want relative to that image.
5. Width and height still set the output size. The reference is scaled to about one megapixel for the model only.
6. With OdinSamKit, `image` appears only for `Qwen视觉`. Without KIT the extra image inputs stay visible; leave them empty.

## External conditioning

![External conditioning](images/wire-external.jpg)

- One side connected: that side is used as-is. The other side is still encoded here.
- Both sides connected: CLIP is not loaded. `Qwen视觉` does not read the reference, and the canvas is the panel size.
- A reference is written only into the side this node encodes. An external conditioning keeps whatever it already had.

## Other widgets

| Widget | Use |
| --- | --- |
| Second text encoder | Ignored |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored. This model is 16 channels, divide by 8 |

## When it fails

| What you see | What to change |
| --- | --- |
| Hidden size 3584 against 4096 | The CLIP is the wrong generation. Gen1 wants Qwen2.5-VL 7B weights |
| VAE channels or downscale do not match | Use the gen1 VAE, not the 64-channel 2.1 VAE |
| Process type is not supported | Use `文本` or `Qwen视觉` |
| Soft image, negative prompt does nothing | More steps, cfg above 1 |
| Changing the CLIP type or latent dropdown does nothing | Expected |
