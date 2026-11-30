"""底模支持表。新增一家时在 FAMILIES 加一条；主流程只查这张表。

更具体的类名放前面（子类先于父类），例如 QwenImage21 必须在 QwenImage 之前。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import node_helpers

from .condition import (
    PROCESS_FLUX_VISION,
    PROCESS_QWEN21_VISION,
    PROCESS_QWEN_VISION,
    PROCESS_ZIMAGE_VISION,
    encode_flux_references,
    encode_qwen21,
    encode_qwen_vision,
    encode_text,
    encode_zimage_vision,
    prepare_qwen21_references,
)


@dataclass(frozen=True)
class Family:
    """一家底模的规格。encode_vision 为空表示参考图编码尚未内置。"""

    id: str
    title: str
    match_names: frozenset[str]
    channels: int
    spatial_ratio: int
    clip_type: str
    vision_process: str | None = None
    vision_inputs: tuple[str, ...] = ()
    size_from_first_ref: bool = False
    encode_vision: Callable | None = None
    clip_count: int = 1
    guidance: float | None = None
    disable_guidance: bool = False
    pixel_output: bool = False
    supported: bool = True
    unsupported_message: str = ""
    vision_message: str = ""


def _encode_qwen_vision(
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
):
    del image2, image3, image_encoder

    def one(prompt, external, label):
        if external is not None:
            return external
        if image is None:
            raise RuntimeError(
                f"{label}：处理类型为「Qwen视觉」但未接图像。请接线图像，或改回「文本」。"
            )
        return encode_qwen_vision(clip, prompt, image=image, vae=vae)

    pos = one(positive, positive_conditioning, "正面条件")
    neg = one(negative, negative_conditioning, "负面条件")
    return pos, neg, None, None


def _encode_qwen21_vision(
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
):
    del image_encoder
    images_vl, vae_images, latent_w, latent_h = prepare_qwen21_references(
        image, image2, image3
    )
    if not images_vl:
        raise RuntimeError(
            "处理类型为「Qwen2.1视觉」但未接参考图。"
            "请至少接 image（最多 image / image2 / image3），或改回「文本」。"
        )
    if vae is None:
        raise RuntimeError("VAE 无效：请外接 VAE。")
    ref_latents = [vae.encode(img) for img in vae_images]
    pos = (
        positive_conditioning
        if positive_conditioning is not None
        else encode_qwen21(clip, positive, images_vl, ref_latents)
    )
    neg = (
        negative_conditioning
        if negative_conditioning is not None
        else encode_qwen21(clip, negative, images_vl, ref_latents)
    )
    return pos, neg, latent_w, latent_h


def _encode_zimage_vision(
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
):
    def one(prompt, external, label):
        if external is not None:
            return external
        if image is None and image2 is None and image3 is None:
            raise RuntimeError(
                f"{label}：处理类型为「ZImage视觉」但未接参考图。"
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
        )

    pos = one(positive, positive_conditioning, "正面条件")
    neg = one(negative, negative_conditioning, "负面条件")
    return pos, neg, None, None


def _attach_reference_latents(conditioning, ref_latents):
    """在已有条件上追加参考图 latent，不覆盖外接条件里原来的参考图。"""
    attached = []
    for item in conditioning:
        meta = dict(item[1]) if len(item) > 1 else {}
        existing = list(meta.get("reference_latents") or [])
        meta["reference_latents"] = existing + ref_latents
        attached.append([item[0], meta])
    return attached


def _encode_flux_vision(spatial_ratio: int):
    def encode(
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
    ):
        del image_encoder
        ref_latents = encode_flux_references(vae, (image, image2, image3), spatial_ratio)

        def one(prompt, external):
            cond = external if external is not None else encode_text(clip, prompt)
            return _attach_reference_latents(cond, ref_latents)

        return (
            one(positive, positive_conditioning),
            one(negative, negative_conditioning),
            None,
            None,
        )

    return encode


def finish_conditioning(family: Family, conditioning, external):
    """只改本节点自己编出来的条件。外接条件里的 guidance 保持原样。"""
    if external is not None:
        return conditioning
    if family.disable_guidance:
        return node_helpers.conditioning_set_values(conditioning, {"guidance": None})
    if family.guidance is not None:
        return node_helpers.conditioning_set_values(conditioning, {"guidance": family.guidance})
    return conditioning


# 子类在前。像素空间 Z-Image 单独占一行，避免被 Z-Image 的 16 通道规格套上。
FAMILIES: tuple[Family, ...] = (
    Family(
        id="zimage_pixel",
        title="Z-Image 像素空间",
        match_names=frozenset({"ZImagePixelSpace"}),
        channels=3,
        spatial_ratio=1,
        clip_type="lumina2",
        pixel_output=True,
    ),
    Family(
        id="qwen_image21",
        title="Qwen Image 2.1",
        match_names=frozenset({"QwenImage21"}),
        channels=64,
        spatial_ratio=16,
        clip_type="qwen_image",
        vision_process=PROCESS_QWEN21_VISION,
        vision_inputs=("image", "image2", "image3"),
        size_from_first_ref=True,
        encode_vision=_encode_qwen21_vision,
    ),
    Family(
        id="qwen_image",
        title="Qwen Image",
        match_names=frozenset({"QwenImage"}),
        channels=16,
        spatial_ratio=8,
        clip_type="qwen_image",
        vision_process=PROCESS_QWEN_VISION,
        vision_inputs=("image",),
        encode_vision=_encode_qwen_vision,
    ),
    Family(
        id="zimage",
        title="Z-Image",
        match_names=frozenset({"ZImage"}),
        channels=16,
        spatial_ratio=8,
        clip_type="lumina2",
        vision_process=PROCESS_ZIMAGE_VISION,
        vision_inputs=("image", "image2", "image3", "image_encoder"),
        encode_vision=_encode_zimage_vision,
    ),
    Family(
        id="flux3",
        title="Flux 3",
        match_names=frozenset({"Flux3"}),
        channels=128,
        spatial_ratio=16,
        clip_type="flux2",
        vision_process=PROCESS_FLUX_VISION,
        vision_inputs=("image", "image2", "image3"),
        encode_vision=_encode_flux_vision(16),
    ),
    Family(
        id="flux2",
        title="Flux 2",
        match_names=frozenset({"Flux2"}),
        channels=128,
        spatial_ratio=16,
        clip_type="flux2",
        vision_process=PROCESS_FLUX_VISION,
        vision_inputs=("image", "image2", "image3"),
        encode_vision=_encode_flux_vision(16),
    ),
    Family(
        id="flux_schnell",
        title="Flux.1 Schnell",
        match_names=frozenset({"FluxSchnell"}),
        channels=16,
        spatial_ratio=8,
        clip_type="flux",
        clip_count=2,
        disable_guidance=True,
        vision_process=PROCESS_FLUX_VISION,
        vision_inputs=("image", "image2", "image3"),
        encode_vision=_encode_flux_vision(8),
    ),
    Family(
        id="flux",
        title="Flux.1",
        match_names=frozenset({"Flux"}),
        channels=16,
        spatial_ratio=8,
        clip_type="flux",
        clip_count=2,
        guidance=3.5,
        vision_process=PROCESS_FLUX_VISION,
        vision_inputs=("image", "image2", "image3"),
        encode_vision=_encode_flux_vision(8),
    ),
)


def resolve_family(model) -> Family | None:
    """按底模配置类的继承链匹配支持表。先匹配到的行生效。"""
    inner = getattr(model, "model", None)
    config = getattr(inner, "model_config", None)
    if config is None:
        return None
    names = {cls.__name__ for cls in type(config).mro()}
    for family in FAMILIES:
        if family.match_names & names:
            return family
    return None


def ref_sized_processes() -> list[str]:
    """出图尺寸来自第一张参考图的处理类型，供界面藏起宽高。"""
    return [
        family.vision_process
        for family in FAMILIES
        if family.supported and family.size_from_first_ref and family.vision_process
    ]


def kit_visibility() -> list[dict]:
    """由支持表生成界面显隐。图像口只在对应处理类型下出现。"""
    rules = []
    for family in FAMILIES:
        if not family.supported or not family.vision_process or not family.vision_inputs:
            continue
        rules.append(
            {
                "watch": "process_type",
                "equals": [family.vision_process],
                "showInputs": list(family.vision_inputs),
                "showWidgets": [],
            }
        )
    hidden_sizes = ref_sized_processes() or ["__none__"]
    rules.append(
        {
            "watch": "process_type",
            "notEquals": hidden_sizes,
            "showInputs": [],
            "showWidgets": ["width", "height"],
        }
    )
    # 这两个控件执行时不读，放进受控列表但没有任何规则把它显示出来
    rules.append(
        {
            "watch": "process_type",
            "equals": ["__hidden__"],
            "showInputs": [],
            "showWidgets": ["clip_type", "latent_kind"],
        }
    )
    return rules


def encode_text_pair(
    clip,
    positive,
    negative,
    positive_conditioning,
    negative_conditioning,
):
    pos = (
        positive_conditioning
        if positive_conditioning is not None
        else encode_text(clip, positive)
    )
    neg = (
        negative_conditioning
        if negative_conditioning is not None
        else encode_text(clip, negative)
    )
    return pos, neg
