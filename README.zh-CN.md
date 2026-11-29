# Text2Image（OdinSam）

ComfyUI **文生图整合节点**：内部加载 CLIP，支持文本 / Qwen 视觉编码，外接 MODEL + VAE，输出 `IMAGE`（接预览即可）。

可选安装同目录下的 **[OdinSamKit](../OdinSamKit)**（**最低 ≥ 0.2.0**），获得分区折叠、中文标签与接线口显隐（弱依赖，不装也能跑；更高小版本向前兼容）。

[English](./README.md)

---

## 安装

```bash
cd ComfyUI/custom_nodes
# 本仓
git clone <本仓地址> Text2Image
# 可选 UI 增强
git clone <OdinSamKit 地址> OdinSamKit
```

或把 `Text2Image`（以及可选的 `OdinSamKit`）放到 `custom_nodes` 后重启 ComfyUI。

节点菜单：**文生图整合 (OdinSam)**（分类 `OdinSam/Text2Image`）。

---

## 第一版能力

| 能力 | 说明 |
|------|------|
| 内部 CLIP | `clip_name` + `clip_type`（对齐官方加载 CLIP） |
| 处理类型 | `文本`（默认）/ `Qwen视觉` / `ZImage视觉` / `Flux视觉`（尚未内置，请外接条件） |
| 提示词 | 正向 / 负向；可外接字符串 |
| 图像口 | 可选；`Qwen视觉` 至少 `image`；`ZImage视觉` 最多 `image`/`image2`/`image3`，可选 `CLIP_VISION` |
| Z-Image 文生图 | `clip_type=lumina2` + 处理类型`文本` + `sd3_qwen`；**AuraFlow 请外接**后再接入 `model` |
| 外接条件 | `positive_conditioning` / `negative_conditioning` 接上则跳过对应内部编码 |
| 采样 | KSampler Advanced 同类参数；默认 4 步 / cfg 1 / euler / simple |
| Latent | `sd3_qwen`（16 通道，默认）或 `sd`（4 通道） |
| 输出 | `图像` → 预览节点 |

---

## 最小连线（文本）

```text
[加载 Diffusion 模型] → model
[加载 VAE]           → vae
节点内选择 CLIP 名称/类型，处理类型=文本，填写提示词
节点输出 图像 → [预览图像]
```

Qwen 文生图请使用匹配的 UNet / VAE，并将 `clip_type` 设为 `qwen_image`，`latent_kind` 用 `sd3_qwen`。

---

## 与 OdinSamKit

**最低版本：OdinSamKit ≥ 0.2.0**（本节点用到分区 / 显隐 / 静态 `labels`；可用 `window.OdinSamKit.version` 查看）。  
不要求跟到每一个 KIT 小版本；`0.2.1+` 只要仍兼容上述能力即可。

节点 `DESCRIPTION` 已嵌入配置：

- `labels`：控件/接线口中文显示名
- 分区：`CLIP` / `提示词` / `模型`
- 显隐：`process_type != 文本` 时显示 `image` 口（按值 hide，不是链式增删口）

未安装 KIT 时：功能照常；`image` 口会一直显示（可选）；无中文 labels / 无折叠。

---

## 验收建议

1. 仅文本：接 MODEL+VAE，跑通出图并预览。  
2. 安装 OdinSamKit：分区可折叠；切到 `Qwen视觉` 后出现图像口。  
3. 外接 CONDITIONING：内部编码应被跳过。  

---

## 许可证

MIT
