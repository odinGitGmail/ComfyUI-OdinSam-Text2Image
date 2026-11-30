# Flux.1

[中文](flux-1.zh-CN.md) · [Index](../README.md)

**Flux.1 Dev** and **Flux.1 Schnell** use the same wiring and different sampling. Flux 2 and Flux 3 are [a separate page](flux-2-and-3.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## Files

| Plug | Use | Do not use |
| --- | --- | --- |
| `model` | Flux.1 Dev or Schnell UNet | Flux 2 or Flux 3 (128 channels) |
| `vae` | Flux.1 VAE: 16 channels, divide by 8 | Flux 2 VAE |
| CLIP | One of the two text encoders | A single file is not enough |
| Second text encoder | The other one. The usual pair is CLIP-L and T5 | The same file as the first slot |

Order does not matter. Roles come from the weights, not the file names. Picking the same file twice errors.

Leave the CLIP-type dropdown alone. The node loads both files as Flux.1. OdinSamKit hides CLIP type and latent kind. The second encoder stays visible and is read only for Flux.1.

## What you can do

1. **Text to image.** Process type `文本`. Canvas is the panel size, aligned to 8.
2. **Text plus up to three references.** Process type `Flux视觉`. Each image is scaled to about 1024², aligned to 8, encoded by the VAE, and attached to both sides. **Canvas size stays the panel.**

Not available: classic img2img, denoise, masks, or a guidance slider. Dev conditioning encoded by this node gets guidance 3.5. Schnell turns guidance off. External conditioning is left untouched.

## Text to image

![Two text encoders](images/wire-two-clip.jpg)

1. Connect the Flux.1 UNet and Flux.1 VAE.
2. Pick two different encoder files.
3. Process type **文本**.
4. Fill the prompt and size. Preview the image.

### Dev

| Widget | Start from |
| --- | --- |
| Steps | 20 or more. The default of 4 looks soft |
| cfg | Leave 1. Strength is the built-in guidance of 3.5 |
| Negative prompt | Barely applies at cfg 1. Write the positive prompt instead |

### Schnell

| Widget | Start from |
| --- | --- |
| Steps | 4 is fine |
| cfg | 1 |
| Guidance | Left off. Nothing to set |

The node does not change your step count when it recognizes Schnell. It only disables guidance.

## Text plus references

Set process type to **Flux视觉**.

![Flux.1 references: both text encoders plus three images, process type Flux视觉](images/wire-flux1-vision.jpg)

1. Same two CLIP files, model, and VAE.
2. Connect at least `image`. Optional `image2` and `image3`.
3. No image is an error.
4. Output size is still the panel.
5. With KIT the three image inputs show only for this process type.
6. Keep the Dev or Schnell sampling from the previous section.

## External conditioning

![External conditioning](images/wire-external.jpg)

- Both sides: the two CLIP files are not loaded. `Flux视觉` does not read images. Canvas is the panel.
- One side, with `Flux视觉`: references are appended on both sides, including the external one. Existing reference latents on that conditioning are kept and the new ones follow them.

## Other widgets

| Widget | Use |
| --- | --- |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored. 16 channels, divide by 8 |

## When it fails

| What you see | What to change |
| --- | --- |
| Encoder missing, or both slots are the same file | Pick two different files |
| VAE is not 16 channels | Do not use the Flux 2 VAE |
| Process type is not supported | Use `文本` or `Flux视觉` |
| Dev looks soft | Raise steps. cfg can stay 1 |
| CLIP type edits do nothing | Expected |
