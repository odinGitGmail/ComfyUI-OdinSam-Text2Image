"""文生图整合节点：内部 CLIP + 文本/视觉编码 + 采样解码；OdinSamKit 可选增强 UI。"""

from __future__ import annotations

import comfy.samplers

from ..kit_bridge import embed_kit_config
from ..encoding.clip_load import list_clip_names, list_clip_types, load_clip
from ..encoding.condition import (
    PROCESS_TYPES,
    PROCESS_TEXT,
    build_conditioning,
)
from ..sampling.pipeline import (
    LATENT_KINDS,
    WIDTH_SPEC,
    HEIGHT_SPEC,
    empty_latent,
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
            "widgets": ["clip_name", "clip_type", "process_type"],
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
    "visibility": [
        {
            "watch": "process_type",
            "notEquals": [PROCESS_TEXT],
            "showInputs": ["image", "image2", "image3", "image_encoder"],
            "showWidgets": [],
        }
    ],
}


class Text2ImageIntegrated:
    """整合文生图：内部加载 CLIP，外接 MODEL/VAE，输出预览用 IMAGE。"""

    CATEGORY = "OdinSam/Text2Image"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("图像",)
    FUNCTION = "generate"
    DESCRIPTION = embed_kit_config(
        "OdinSam Text2Image：内部 CLIP + 文本/Qwen视觉/ZImage视觉编码 + 采样解码。"
        "Z-Image 文生图请用 clip_type=lumina2；AuraFlow 请外接后接入 model。"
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
    ):
        # 两侧都已外接条件时，不必加载 CLIP（省显存）
        need_clip = positive_conditioning is None or negative_conditioning is None
        clip = load_clip(clip_name, clip_type) if need_clip else None

        pos = build_conditioning(
            process_type=process_type,
            clip=clip,
            prompt=positive,
            image=image,
            image2=image2,
            image3=image3,
            image_encoder=image_encoder,
            vae=vae,
            external_cond=positive_conditioning,
            side_label="正面条件",
        )
        neg = build_conditioning(
            process_type=process_type,
            clip=clip,
            prompt=negative,
            image=image,
            image2=image2,
            image3=image3,
            image_encoder=image_encoder,
            vae=vae,
            external_cond=negative_conditioning,
            side_label="负面条件",
        )

        latent = empty_latent(width, height, batch_size, latent_kind)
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
        image_out = vae_decode(vae, sampled)
        return (image_out,)


NODE_CLASS_MAPPINGS = {
    "OdinSamText2Image": Text2ImageIntegrated,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "OdinSamText2Image": "文生图整合 (OdinSam)",
}
