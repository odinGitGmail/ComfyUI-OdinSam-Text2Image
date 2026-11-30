"""空 Latent → KSampler Advanced → VAE Decode。"""

from __future__ import annotations

import torch
import comfy.model_management
from nodes import common_ksampler, MAX_RESOLUTION


# (通道数, 空间下采样)。下采样同时是像素边长对齐单位。
_LATENT_SPECS = {
    "sd3_qwen": (16, 8),        # Qwen Image 一代、Z-Image、Flux.1
    "qwen_image_2_1": (64, 16),  # Qwen Image 2.1
    "flux2": (128, 16),          # Flux 2、Flux 3
    "sd": (4, 8),                # SD、AuraFlow
}


def empty_latent(
    width: int,
    height: int,
    batch_size: int,
    latent_kind: str | None = None,
    *,
    channels: int | None = None,
    spatial_ratio: int | None = None,
):
    """做全零空 Latent。传入 channels 时以支持表为准，否则回退 latent_kind。"""
    if channels is None or spatial_ratio is None:
        spec = _LATENT_SPECS.get(latent_kind)
        if spec is None:
            raise RuntimeError(f"未知空 Latent 类型：{latent_kind!r}")
        channels, spatial_ratio = spec
    ratio = spatial_ratio
    width = max(ratio, (int(width) // ratio) * ratio)
    height = max(ratio, (int(height) // ratio) * ratio)
    device = comfy.model_management.intermediate_device()
    dtype = comfy.model_management.intermediate_dtype()
    samples = torch.zeros(
        [batch_size, channels, height // ratio, width // ratio],
        device=device,
        dtype=dtype,
    )
    return {"samples": samples, "downscale_ratio_spacial": ratio}


def sample_advanced(
    model,
    *,
    add_noise: str,
    seed: int,
    steps: int,
    cfg: float,
    sampler_name: str,
    scheduler: str,
    positive,
    negative,
    latent_image,
    start_at_step: int,
    end_at_step: int,
    return_with_leftover_noise: str,
):
    force_full_denoise = return_with_leftover_noise != "enable"
    disable_noise = add_noise == "disable"
    return common_ksampler(
        model,
        seed,
        steps,
        cfg,
        sampler_name,
        scheduler,
        positive,
        negative,
        latent_image,
        denoise=1.0,
        disable_noise=disable_noise,
        start_step=start_at_step,
        last_step=end_at_step,
        force_full_denoise=force_full_denoise,
    )


def vae_decode(vae, latent):
    if vae is None:
        raise RuntimeError("VAE 无效：请外接 VAE。")
    return vae.decode(latent["samples"])


def pixels_from_latent(latent):
    """像素空间底模的采样结果就是图像，不再经过 VAE。"""
    image = latent["samples"].movedim(1, -1).float()
    if image.numel() and float(image.min()) < 0:
        image = (image + 1.0) / 2.0
    return image.clamp(0, 1)


# 供 INPUT_TYPES 引用
LATENT_KINDS = ["sd3_qwen", "qwen_image_2_1", "flux2", "sd"]
WIDTH_SPEC = {"default": 768, "min": 16, "max": MAX_RESOLUTION, "step": 8}
HEIGHT_SPEC = {"default": 1376, "min": 16, "max": MAX_RESOLUTION, "step": 8}
