"""文生图整合节点：内部 CLIP + 文本/视觉编码 + 采样解码；OdinSamKit 可选增强 UI。"""

from __future__ import annotations

import comfy.samplers

from ..kit_bridge import embed_kit_config
from ..encoding.clip_load import list_clip_names, list_clip_types, load_clip
from ..encoding.condition import (
    PROCESS_TYPES,
    PROCESS_TEXT,
)
from ..encoding.checks import check_conditioning, check_vae
from ..encoding.families import (
    FAMILIES,
    encode_text_pair,
    finish_conditioning,
    kit_visibility,
    resolve_family,
)
from ..sampling.pipeline import (
    LATENT_KINDS,
    WIDTH_SPEC,
    HEIGHT_SPEC,
    empty_latent,
    pixels_from_latent,
    sample_advanced,
    vae_decode,
)

# ---------------------------------------------------------------------------
# OdinSamKit 分区 / 显隐声明（无 KIT 时仅多一段 DESCRIPTION，不影响运行）
# ---------------------------------------------------------------------------
_KIT_CONFIG = {
    "version": 1,
    # OdinSamKit 最低 >= 0.2.0：界面显示名（不影响内部 name / 连线）
    "labels": {
        "clip_name": "加载CLIP",
        "clip_name2": "第二文本编码器",
        "clip_type": "加载CLIP类型",
        "process_type": "处理类型",
        "positive": "正向提示词",
        "negative": "负向提示词",
        "image": "图像",
        "image2": "图像2",
        "image3": "图像3",
        "image_encoder": "CLIP视觉编码器",
        "model": "模型",
        "vae": "VAE",
        "positive_conditioning": "正面条件(外接)",
        "negative_conditioning": "负面条件(外接)",
        "latent_kind": "空Latent类型",
        "width": "宽度",
        "height": "高度",
        "batch_size": "批量大小",
        "add_noise": "添加噪声",
        "seed": "随机种",
        "steps": "步数",
        "cfg": "cfg",
        "sampler_name": "采样器名称",
        "scheduler": "调度器",
        "start_at_step": "开始步数",
        "end_at_step": "结束步数",
        "return_with_leftover_noise": "返回剩余噪声",
    },
    "sections": [
        {
            "id": "clip",
            "title": "CLIP",
            "widgets": ["clip_name", "clip_name2", "clip_type", "process_type"],
            "inputs": ["image_encoder"],
            "defaultCollapsed": False,
        },
        {
            "id": "prompt",
            "title": "提示词",
            "widgets": ["positive", "negative"],
            "inputs": ["image", "image2", "image3"],
            "defaultCollapsed": False,
        },
        {
            "id": "model",
            "title": "模型",
            "widgets": [
                "latent_kind",
                "width",
                "height",
                "batch_size",
                "add_noise",
                "seed",
                "steps",
                "cfg",
                "sampler_name",
                "scheduler",
                "start_at_step",
                "end_at_step",
                "return_with_leftover_noise",
            ],
            "inputs": ["model", "vae", "positive_conditioning", "negative_conditioning"],
            "defaultCollapsed": False,
        },
    ],
    "visibility": kit_visibility(),
}


class Text2ImageIntegrated:
    """整合文生图：内部加载 CLIP，外接 MODEL/VAE，输出预览用 IMAGE。"""

    CATEGORY = "OdinSam/Text2Image"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("图像",)
    FUNCTION = "generate"
    DESCRIPTION = embed_kit_config(
        "OdinSam Text2Image：内部 CLIP + 文本/Qwen视觉/Qwen2.1视觉/ZImage视觉/Flux视觉编码 + 采样解码。"
        "空 Latent 的通道数、下采样和 CLIP 类型按底模支持表决定，这两个下拉不再生效。"
        "Qwen2.1视觉的出图尺寸跟第一张参考图，大约缩到 1024 边长。"
        "Flux.1 需要两个文本编码器（第二项只在这一家使用）。Flux视觉最多三张参考图，出图尺寸仍用面板宽高。"
        "目前支持 Qwen Image、Qwen Image 2.1、Z-Image、Z-Image 像素空间、Flux.1、Flux 2、Flux 3。不支持 AuraFlow，接进 model 会报不在支持列表，请用官方节点。"
        "步数和 cfg 不会跟着底模改。默认 4 步、cfg 1 只适合 Qwen 2.1 Turbo 这类；Qwen 一代通常要加步数并提高 cfg，负向只在 cfg 大于 1 时才明显。Flux.1 Dev 通常要加步数，cfg 仍常为 1。Schnell 可维持 4 步、cfg 1。"
        "可选安装 OdinSamKit（最低>=0.2.0）获得分区折叠、中文标签与接线口显隐。"
        "外接正面/负面 CONDITIONING 时跳过对应内部编码。",
        _KIT_CONFIG,
    )

    @classmethod
    def INPUT_TYPES(cls):
        clip_names = list_clip_names()
        if not clip_names:
            clip_names = [""]

        # 控件声明顺序尽量贴近面板分区：CLIP → 提示词 → 模型/采样
        return {
            "required": {
                "clip_name": (clip_names,),
                "clip_type": (list_clip_types(), {"default": "qwen_image"}),
                "process_type": (PROCESS_TYPES, {"default": PROCESS_TEXT}),
                "positive": (
                    "STRING",
                    {"multiline": True, "default": "", "dynamicPrompts": True},
                ),
                "negative": (
                    "STRING",
                    {"multiline": True, "default": "", "dynamicPrompts": True},
                ),
                "model": ("MODEL",),
                "vae": ("VAE",),
                "latent_kind": (LATENT_KINDS, {"default": "sd3_qwen"}),
                "width": ("INT", WIDTH_SPEC),
                "height": ("INT", HEIGHT_SPEC),
                "batch_size": ("INT", {"default": 1, "min": 1, "max": 64}),
                "add_noise": (["enable", "disable"], {"default": "enable"}),
                "seed": (
                    "INT",
                    {
                        "default": 0,
                        "min": 0,
                        "max": 0xFFFFFFFFFFFFFFFF,
                        "control_after_generate": True,
                    },
                ),
                "steps": ("INT", {"default": 4, "min": 1, "max": 10000}),
                "cfg": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 100.0, "step": 0.1, "round": 0.01},
                ),
                "sampler_name": (comfy.samplers.KSampler.SAMPLERS, {"default": "euler"}),
                "scheduler": (comfy.samplers.KSampler.SCHEDULERS, {"default": "simple"}),
                "start_at_step": ("INT", {"default": 0, "min": 0, "max": 10000}),
                "end_at_step": ("INT", {"default": 10000, "min": 0, "max": 10000}),
                "return_with_leftover_noise": (
                    ["disable", "enable"],
                    {"default": "disable"},
                ),
            },
            "optional": {
                "image": ("IMAGE",),
                "image2": ("IMAGE",),
                "image3": ("IMAGE",),
                "image_encoder": ("CLIP_VISION",),
                "positive_conditioning": ("CONDITIONING",),
                "negative_conditioning": ("CONDITIONING",),
                "clip_name2": (clip_names,),
            },
        }

    def generate(
        self,
        model,
        vae,
        clip_name,
        clip_type,
        process_type,
        positive,
        negative,
        latent_kind,
        width,
        height,
        batch_size,
        add_noise,
        seed,
        steps,
        cfg,
        sampler_name,
        scheduler,
        start_at_step,
        end_at_step,
        return_with_leftover_noise,
        image=None,
        image2=None,
        image3=None,
        image_encoder=None,
        positive_conditioning=None,
        negative_conditioning=None,
        clip_name2=None,
    ):
        family = resolve_family(model)
        if family is None:
            supported = "、".join(item.title for item in FAMILIES if item.supported)
            raise RuntimeError(f"当前底模不在支持列表中。目前支持：{supported}。")
        if not family.supported:
            raise RuntimeError(family.unsupported_message)
        if not family.pixel_output:
            check_vae(vae, family)

        # 两侧都已外接条件时，不必加载 CLIP（省显存）
        # clip_type / latent_kind 保留给旧工作流；实际以支持表里这一家为准
        need_clip = positive_conditioning is None or negative_conditioning is None
        extra_names = (clip_name2 or "",) if family.clip_count > 1 else ()
        clip = load_clip(clip_name, family.clip_type, extra_names=extra_names) if need_clip else None
        del clip_type, latent_kind

        if not need_clip or process_type == PROCESS_TEXT:
            pos, neg = encode_text_pair(
                clip,
                positive,
                negative,
                positive_conditioning,
                negative_conditioning,
            )
            latent_w, latent_h = width, height
        elif process_type == family.vision_process:
            if family.encode_vision is None:
                raise RuntimeError(family.vision_message or "该底模的参考图编码尚未内置。")
            pos, neg, latent_w, latent_h = family.encode_vision(
                clip,
                positive,
                negative,
                image,
                image2,
                image3,
                image_encoder,
                vae,
                positive_conditioning,
                negative_conditioning,
            )
            if latent_w is None:
                latent_w, latent_h = width, height
        else:
            allowed = "「文本」"
            if family.vision_process:
                allowed += f"或「{family.vision_process}」"
            raise RuntimeError(
                f"底模 {family.title} 不支持处理类型「{process_type}」。请改用{allowed}。"
            )

        pos = finish_conditioning(family, pos, positive_conditioning)
        neg = finish_conditioning(family, neg, negative_conditioning)
        check_conditioning(model, pos, "正面条件", family)
        check_conditioning(model, neg, "负面条件", family)

        latent = empty_latent(
            latent_w,
            latent_h,
            batch_size,
            channels=family.channels,
            spatial_ratio=family.spatial_ratio,
        )
        (sampled,) = sample_advanced(
            model,
            add_noise=add_noise,
            seed=seed,
            steps=steps,
            cfg=cfg,
            sampler_name=sampler_name,
            scheduler=scheduler,
            positive=pos,
            negative=neg,
            latent_image=latent,
            start_at_step=start_at_step,
            end_at_step=end_at_step,
            return_with_leftover_noise=return_with_leftover_noise,
        )
        image_out = pixels_from_latent(sampled) if family.pixel_output else vae_decode(vae, sampled)
        return (image_out,)


NODE_CLASS_MAPPINGS = {
    "Text2Image": Text2ImageIntegrated,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Text2Image": "文生图整合 (OdinSam)",
}
