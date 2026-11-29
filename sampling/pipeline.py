"""空 Latent → KSampler Advanced → VAE Decode。"""

from __future__ import annotations

import torch
import comfy.model_management
from nodes import common_ksampler, MAX_RESOLUTION


def empty_latent(width: int, height: int, batch_size: int, latent_kind: str):
    """sd3_qwen：16 通道（Qwen / SD3）；sd：4 通道。"""
    device = comfy.model_management.intermediate_device()
    dtype = comfy.model_management.intermediate_dtype()
    channels = 16 if latent_kind == "sd3_qwen" else 4
    samples = torch.zeros(
        [batch_size, channels, height // 8, width // 8],
        device=device,
        dtype=dtype,
    )
    return {"samples": samples, "downscale_ratio_spacial": 8}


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


# 供 INPUT_TYPES 引用
LATENT_KINDS = ["sd3_qwen", "sd"]
WIDTH_SPEC = {"default": 768, "min": 16, "max": MAX_RESOLUTION, "step": 8}
HEIGHT_SPEC = {"default": 1376, "min": 16, "max": MAX_RESOLUTION, "step": 8}
