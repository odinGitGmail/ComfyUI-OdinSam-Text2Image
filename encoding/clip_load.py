"""内部加载 CLIP（名称 + 类型），与官方「加载 CLIP」行为对齐。"""

from __future__ import annotations

import folder_paths
import comfy.sd
import torch


def list_clip_names():
    return folder_paths.get_filename_list("text_encoders")


def list_clip_types():
    """尽量跟官方 CLIPLoader 类型列表保持一致。"""
    try:
        from nodes import CLIPLoader

        return list(CLIPLoader.INPUT_TYPES()["required"]["type"][0])
    except Exception:
        return [
            "stable_diffusion",
            "sd3",
            "flux",
            "flux2",
            "flux3",
            "qwen_image",
            "omnigen2",
            "hunyuan_image",
        ]


def load_clip(clip_name: str, clip_type: str = "qwen_image", device: str = "default"):
    clip_type_enum = getattr(comfy.sd.CLIPType, clip_type.upper(), comfy.sd.CLIPType.STABLE_DIFFUSION)
    model_options = {}
    if device == "cpu":
        model_options["load_device"] = model_options["offload_device"] = torch.device("cpu")

    clip_path = folder_paths.get_full_path_or_raise("text_encoders", clip_name)
    return comfy.sd.load_clip(
        ckpt_paths=[clip_path],
        embedding_directory=folder_paths.get_folder_paths("embeddings"),
        clip_type=clip_type_enum,
        model_options=model_options,
    )
