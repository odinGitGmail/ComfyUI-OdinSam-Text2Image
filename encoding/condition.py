"""条件编码：文本 / Qwen 视觉 / ZImage 视觉；外接 CONDITIONING 可跳过内部编码。"""

from __future__ import annotations

import math

import comfy.utils
import node_helpers


PROCESS_TEXT = "文本"
PROCESS_QWEN_VISION = "Qwen视觉"
PROCESS_FLUX_VISION = "Flux视觉"
PROCESS_ZIMAGE_VISION = "ZImage视觉"

PROCESS_TYPES = [
    PROCESS_TEXT,
    PROCESS_QWEN_VISION,
    PROCESS_ZIMAGE_VISION,
    PROCESS_FLUX_VISION,
]


def encode_text(clip, prompt: str):
    """通用 CLIP 文本编码（等同 CLIP Text Encode）。"""
    if clip is None:
        raise RuntimeError("CLIP 无效：内部加载失败或未选中有效 CLIP 文件。")
    tokens = clip.tokenize(prompt or "")
    return clip.encode_from_tokens_scheduled(tokens)


def encode_qwen_vision(clip, prompt: str, image=None, vae=None):
    """对齐官方 Text Encode Qwen Image Edit：可选图像 + 可选 VAE reference latent。"""
    if clip is None:
        raise RuntimeError("CLIP 无效：内部加载失败或未选中有效 CLIP 文件。")

    ref_latent = None
    if image is None:
        images = []
    else:
        samples = image.movedim(-1, 1)
        total = int(1024 * 1024)
        scale_by = math.sqrt(total / (samples.shape[3] * samples.shape[2]))
        width = round(samples.shape[3] * scale_by)
        height = round(samples.shape[2] * scale_by)
        s = comfy.utils.common_upscale(samples, width, height, "area", "disabled")
        image = s.movedim(1, -1)
        images = [image[:, :, :, :3]]
        if vae is not None:
            ref_latent = vae.encode(image[:, :, :, :3])

    tokens = clip.tokenize(prompt or "", images=images)
    conditioning = clip.encode_from_tokens_scheduled(tokens)
    if ref_latent is not None:
        conditioning = node_helpers.conditioning_set_values(
            conditioning, {"reference_latents": [ref_latent]}, append=True
        )
    return conditioning


def encode_zimage_vision(
    clip,
    prompt: str,
    *,
    image_encoder=None,
    vae=None,
    image1=None,
    image2=None,
    image3=None,
    auto_resize_images: bool = True,
):
    """对齐官方 TextEncodeZImageOmni（最多 3 张参考图）。"""
    if clip is None:
        raise RuntimeError("CLIP 无效：内部加载失败或未选中有效 CLIP 文件。")

    ref_latents = []
    images = [img for img in (image1, image2, image3) if img is not None]

    prompt_list = []
    template = None
    if len(images) > 0:
        prompt_list = ["<|im_start|>user\n<|vision_start|>"]
        prompt_list += ["<|vision_end|><|vision_start|>"] * (len(images) - 1)
        prompt_list += ["<|vision_end|><|im_end|>"]
        template = "<|vision_end|>{}<|im_end|>\n<|im_start|>assistant\n<|vision_start|>"

    encoded_images = []

    for image in images:
        if image_encoder is not None:
            encoded_images.append(image_encoder.encode_image(image))

        if vae is not None:
            enc_image = image
            if auto_resize_images:
                samples = image.movedim(-1, 1)
                total = int(1024 * 1024)
                scale_by = math.sqrt(total / (samples.shape[3] * samples.shape[2]))
                width = round(samples.shape[3] * scale_by / 8.0) * 8
                height = round(samples.shape[2] * scale_by / 8.0) * 8
                enc_image = comfy.utils.common_upscale(
                    samples, width, height, "area", "disabled"
                ).movedim(1, -1)
            ref_latents.append(vae.encode(enc_image))

    tokens = clip.tokenize(prompt or "", llama_template=template)
    conditioning = clip.encode_from_tokens_scheduled(tokens)

    extra_text_embeds = []
    for p in prompt_list:
        tokens = clip.tokenize(p, llama_template="{}")
        text_embeds = clip.encode_from_tokens_scheduled(tokens)
        extra_text_embeds.append(text_embeds[0][0])

    if len(ref_latents) > 0:
        conditioning = node_helpers.conditioning_set_values(
            conditioning, {"reference_latents": ref_latents}, append=True
        )
    if len(encoded_images) > 0:
        conditioning = node_helpers.conditioning_set_values(
            conditioning, {"clip_vision_outputs": encoded_images}, append=True
        )
    if len(extra_text_embeds) > 0:
        conditioning = node_helpers.conditioning_set_values(
            conditioning, {"reference_latents_text_embeds": extra_text_embeds}, append=True
        )

    return conditioning


def build_conditioning(
    *,
    process_type: str,
    clip,
    prompt: str,
    image=None,
    image2=None,
    image3=None,
    image_encoder=None,
    vae=None,
    auto_resize_images: bool = True,
    external_cond=None,
    side_label: str = "条件",
):
    """若已外接 CONDITIONING 则直接使用；否则按处理类型内部编码。"""
    if external_cond is not None:
        return external_cond

    if process_type == PROCESS_TEXT:
        return encode_text(clip, prompt)

    if process_type == PROCESS_QWEN_VISION:
        if image is None:
            raise RuntimeError(
                f"{side_label}：处理类型为「Qwen视觉」但未接图像。请接线图像，或改回「文本」。"
            )
        return encode_qwen_vision(clip, prompt, image=image, vae=vae)

    if process_type == PROCESS_ZIMAGE_VISION:
        if image is None and image2 is None and image3 is None:
            raise RuntimeError(
                f"{side_label}：处理类型为「ZImage视觉」但未接参考图。"
                "请至少接 image（最多 image / image2 / image3），或改回「文本」。"
            )
        return encode_zimage_vision(
            clip,
            prompt,
            image_encoder=image_encoder,
            vae=vae,
            image1=image,
            image2=image2,
            image3=image3,
            auto_resize_images=auto_resize_images,
        )

    if process_type == PROCESS_FLUX_VISION:
        raise RuntimeError(
            f"{side_label}：第一版尚未内置「Flux视觉」编码实现。"
            "请改用「文本」/「Qwen视觉」/「ZImage视觉」，或外接正面/负面 CONDITIONING。"
        )

    raise RuntimeError(f"未知处理类型：{process_type!r}")
