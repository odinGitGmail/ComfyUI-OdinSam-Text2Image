# 给 OdinSamKit Agent 的修改请求

> 来源：Text2Image 业务侧复现（问题仍在）  
> 目标仓：`D:\gitee\Comfyui_CustomNodes\OdinSamKit`  
> 当前 KIT 约：**v0.2.5**（用户侧仍复现）  
> **不要改** Text2Image / FormatPaths 业务仓  
> 建议标签：`[实施模式]`

把下面「粘贴块」整段发给 **ComfyUI-KIT / OdinSamKit** 对话即可。

---

## 粘贴块（从头复制到尾）

```text
[实施模式]
请继续修 OdinSamKit（约 v0.2.5）：节点高度仍会异常拉高内部控件；本次补充「combo/select 被拉高」的实锤截图现象。
不要改 Text2Image / FormatPaths 业务仓。

## 现象（仍在）
节点「文生图整合 (OdinSam)」：
1. 「CLIP」「提示词」「模型」分区标题区域变成大块空白条（像被撑高的空槽）。
2. 「模型」区里的 combo/select（空Latent类型、添加噪声、采样器名称、调度器）行高明显大于旁边的 INT/FLOAT 行，select 框异常偏高。
3. 用户感受不变：节点外框高度会连带把内部控件（尤其是 select / 多行文本）拉高。

## 复现
1. OdinSamKit + Text2Image，拖出「文生图整合 (OdinSam)」。
2. 展开「模型」分区（或保持默认展开），观察上述 combo 行高。
3. 折叠部分分区 / 拉高节点外框后再看：空白分区条与 select 是否更夸张。

## 原因倾向（请 KIT 核实）
- refreshNodeSize 保高 / 折叠后外框不收 → 剩余高度被 DOM/canvas 控件吃掉。
- setWidgetVisible 对 combo 使用 oskHidden / computeSize 后，恢复显示时行高未回到正常 combo 高度。
- 分区标题 widget 自身也被节点高度拉伸，形成大块空条。
请与 FormatPaths 侧 HANDOFF 里关于 refreshNodeSize / 分区错位空白的请求一并回归，避免两头打架（保用户高度 vs 内容变矮应收、控件不悬空）。

## 期望
1. combo/select、INT、分区标题行高稳定，不随节点被拉高而等比/吞剩余空间变高。
2. 折叠后外框应收至接近内容高；不应留下大块空分区条。
3. 手动拉宽仍尽量保留；高度策略需同时满足：用户拖拽意图 + 折叠/显隐后不撑控件。

## 涉及文件（预期）
- web/core/widget_utils.js（refreshNodeSize、setWidgetVisible）
- web/sections/section_header.js / section_controller.js
- 必要时 apply_kit.js 刷新顺序

## 验收
1. Text2Image「模型」区：空Latent类型/添加噪声/采样器/调度器 行高与普通下拉一致，不明显高于 INT 行。
2. 折叠 CLIP/提示词/模型 后无大块空白标题槽；展开后控件不错位。
3. FormatPaths +/- 与分区折叠回归不恶化。
4. 版本递增并按约定同步 Desktop。

## 明确不做
- 不改 Text2Image / FormatPaths 业务代码。
- 不破坏 sections / visibility / linkChains 约定。
```

---

## 备注（业务侧）

| 项 | 说明 |
|----|------|
| Text2Image 是否要改 | **否**（声明正常；属 KIT 布局/尺寸） |
| 最低 KIT 版本 | 仍 ≥ 0.2.0；本项为体验缺陷，不抬最低版本 |
| 关联 | 前序「折叠后 multiline 被撑高」；FormatPaths `docs/HANDOFF-OdinSamKit.md` 中的尺寸/空白问题请一并根治 |
