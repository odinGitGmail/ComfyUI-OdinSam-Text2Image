# Flux 2 and Flux 3

[中文](flux-2-and-3.zh-CN.md) · [Index](../README.md)

Flux 2 and Flux 3 share the canvas: 128 channels, edges divide by 16, up to three references, output size from the panel. Their CLIP setup is different. Flux.1 is [Flux.1](flux-1.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## Shared model and VAE

| Plug | Use |
| --- | --- |
| `model` | A Flux 2 UNet or a Flux 3 UNet. The node tells them apart |
| `vae` | The Flux 2 VAE: 128 channels, downscale 16. Flux 3 uses this same class. Do not use the Flux.1 16-channel VAE |

Size widgets step by 8 and then align to 16. 776 becomes 768. Type multiples of 16.

The second text encoder is ignored. CLIP type and the latent dropdown are ignored.

## Flux 2: CLIP inside this node

Pick the one encoder that matches your checkpoint:

- Qwen3-4B weights (Klein 4B)
- Qwen3-VL 8B weights (Klein)
- Mistral 24B weights (full Flux 2 encoder, including the pruned file)

The node loads that single file as Flux 2 and identifies it from the weights, not the file name.

### Text to image

![Text-to-image wiring](images/wire-text.jpg)

1. Connect the Flux 2 UNet and the 128-channel VAE.
2. Pick one CLIP file.
3. Process type **文本**.
4. Fill the prompt and size. Preview the image.

Steps and cfg stay where you set them. Klein builds are often few steps at cfg 1. The Mistral encoder usually wants more steps. Follow the checkpoint notes. At cfg 1 the negative prompt barely applies.

### Text plus up to three references

Set process type to **Flux视觉**.

![Flux 2 references: one CLIP plus three images, process type Flux视觉](images/wire-flux-vision.jpg)

1. Connect at least `image`, then `image2` and `image3` if you have them.
2. Each image is scaled to about 1024², aligned to 16, and VAE-encoded onto the conditioning.
3. Output size remains the panel.
4. With KIT the three image inputs show only for this process type.

## Flux 3: do not use the CLIP dropdown

Official Flux 3 text encoding is **Qwen3-VL-4B** weights loaded as Flux 3.

This node still loads the Flux 3 CLIP slot as Flux 2. A Qwen3-VL-4B file is then read as Klein, the widths do not match, and the run errors. So:

- Do not put the Flux 3 CLIP in **加载 CLIP**.
- Use ComfyUI's own CLIP loader, type **flux3**, file of the Qwen3-VL-4B class.
- Encode positive and negative with the official text-encode node.
- Connect both conditionings here. The UNet is still the Flux 3 model. The VAE is still the 128-channel one.
- Leave process type on **文本**.

![External conditioning](images/wire-external.jpg)

With both sides connected, this node skips its own CLIP and still builds the empty latent, samples, and decodes. Set steps and cfg yourself.

### Flux 3 references

Both-external mode does not read `image`. Build the references outside, on the conditioning, and then connect it. The usual path is the official Reference Latent node: encode with the same 128-channel VAE, attach the latents to positive and negative, then plug those into this node.

Do not use `Flux视觉` for Flux 3. That path needs the internal CLIP.

## External conditioning for Flux 2

- Both sides: CLIP is not loaded, and `Flux视觉` does not read images. Canvas is the panel.
- One side plus `Flux视觉`: references are appended to both sides. Use this only when the internal Flux 2 CLIP is the one doing the encode.

## Other widgets

| Widget | Use |
| --- | --- |
| Second text encoder | Ignored |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored. 128 channels, divide by 16 |

## When it fails

| What you see | What to change |
| --- | --- |
| Flux 3 errors on conditioning width | Stop using the internal CLIP. Official loader, type flux3, then external conditioning |
| VAE reports 16 channels | Use the Flux 2 VAE |
| Process type is not supported | Flux 2: `文本` or `Flux视觉`. Flux 3: `文本` plus external conditioning |
| Output is 8 pixels smaller than typed | Use a multiple of 16 |
