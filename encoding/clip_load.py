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


def load_clip(clip_name: str, clip_type: str = "qwen_image", device: str = "default", extra_names=()):
    """按用户选中的文件加载。多个文件时由 ComfyUI 按权重识别角色，不看文件名。"""
    clip_type_enum = getattr(comfy.sd.CLIPType, clip_type.upper(), comfy.sd.CLIPType.STABLE_DIFFUSION)
    model_options = {}
    if device == "cpu":
        model_options["load_device"] = model_options["offload_device"] = torch.device("cpu")

    names = [clip_name, *extra_names]
    if any(not name for name in names):
        raise RuntimeError("该底模需要的文本编码器没有选全。请把每一项都选上，加载时按权重识别，不看文件名。")
    if len(names) > 1 and len(set(names)) < len(names):
        raise RuntimeError("需要的多个文本编码器不能选成同一个。请再选一个不同的文件。")
    paths = [folder_paths.get_full_path_or_raise("text_encoders", name) for name in names]
    return comfy.sd.load_clip(
        ckpt_paths=paths,
        embedding_directory=folder_paths.get_folder_paths("embeddings"),
        clip_type=clip_type_enum,
        model_options=model_options,
    )
