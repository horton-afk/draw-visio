# draw-visio

生成可编辑的 Visio 技术图。技能入口为 [SKILL.md](SKILL.md)，包含中文多行文本、原生矩形、动态连接线和横向 A4 模板。

## 使用

将仓库作为 draw-visio 技能目录安装，保留 scripts、agents 和 assets。Python 3 环境需安装 lxml。

将 SKILL.md 中的 JSON 示例保存为 input.json，运行 `python3 scripts/draw.py input.json output.vsdx`。坐标以左上角为原点，单位为毫米。

Word 或 SVG 插图需由助手先分析并重建为节点和边。脚本仅接收 JSON。复杂布线需人工复核。
