# Z-Image pixel space

[中文](z-image-pixel.zh-CN.md) · [Index](../README.md)

**Pixel-space Z-Image** only. Regular Z-Image, including Base, Turbo, and references, is [Z-Image](z-image.md).

Node: **文生图整合 (OdinSam)**, category `OdinSam/Text2Image`.

![Node](images/node.png)

## How it differs

Pixel space samples the picture itself. The result is already an image. The VAE does not decode it.

| | Pixel space | Regular Z-Image |
| --- | --- | --- |
| Operations | Text to image only | Text to image, plus up to three references |
| Empty latent | 3 channels at the full pixel size | 16 channels, edges divide by 8 |
| VAE | A wire is still required. It is not used to decode | A real 16-channel VAE |
| Process type | `文本` only | `文本` or `ZImage视觉` |

`ZImage视觉` on a pixel-space model errors.

## Files

| Plug | Use |
| --- | --- |
| `model` | Pixel-space Z-Image UNet |
| `vae` | Any VAE you can connect. It is not checked and not used to decode. The input is required, so the run will not start with it empty |
| CLIP file | Qwen3-4B weights, same as regular Z-Image |

Leave the CLIP type alone. File names are not used.

## Text to image

![Text-to-image wiring](images/wire-text.jpg)

1. Connect the pixel-space UNet.
2. Connect some VAE only so the input is filled. Do not judge the picture by that VAE.
3. Pick a Qwen3-4B CLIP file.
4. Process type **文本**.
5. Fill the prompt.
6. Width and height are the output pixels. They are not divided by 8. 1024×1024 stays 1024×1024. Large sizes cost memory.
7. Preview the image.

Steps and cfg are yours to set. At cfg 1 the negative prompt barely applies. If the picture looks flat, raise steps and cfg.

Ignore the second encoder, the three image inputs, and the CLIP vision input.

## External conditioning

![External conditioning](images/wire-external.jpg)

Both sides skip CLIP loading. Size is still the panel, and the sample is still returned as an image. One side leaves the other side on this node's prompt.

## Other widgets

| Widget | Use |
| --- | --- |
| Add noise | Leave enable |
| Seed | Fix it to reproduce |
| Start / end step | Leave 0 and 10000 |
| Return leftover noise | Leave disable |
| Empty-latent dropdown | Ignored |

## When it fails

| What you see | What to change |
| --- | --- |
| Process type must be `文本` | Set it back to `文本` |
| Output is one eighth of the panel | The UNet is regular Z-Image, not pixel space |
| Conditioning width does not match | Use Qwen3-4B weights |
| You wanted references | This model has none. Use regular Z-Image |
