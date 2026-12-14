# draw-visio

生成可编辑的 Visio 技术图。技能入口为 [SKILL.md](SKILL.md)，包含中文多行文本、原生矩形、动态连接线和横向 A4 模板。

## Windows 上安装到 Codex 桌面客户端

以下步骤适用于使用 Windows 本机环境的 Codex 本地任务。若任务在 WSL 内运行，请在对应 Linux 环境的 `$HOME/.agents/skills` 下安装，并在该环境配置 Python。此处的本地安装不保证同步到 ChatGPT 的技能列表。

### 首次安装

先安装 [Git for Windows](https://git-scm.com/download/win) 和 [Python 3](https://www.python.org/downloads/windows/)。打开普通 PowerShell，运行 `git --version` 和 `python --version` 检查环境。若电脑使用 `py -3` 启动 Python，请将下文命令中的 `python` 替换为 `py -3`。

```powershell
$skills = Join-Path $HOME '.agents\skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
git clone https://github.com/horton-afk/draw-visio.git "$skills\draw-visio"
python -m pip install lxml
```

如果目标文件夹已存在，请先确认它是本仓库的副本，再按下方步骤更新。

### 验证安装

在 PowerShell 中运行以下命令。前三项应均返回 `True`，最后一项应输出 lxml 版本号。

```powershell
$skill = Join-Path $HOME '.agents\skills\draw-visio'
Test-Path "$skill\SKILL.md"
Test-Path "$skill\scripts\draw.py"
Test-Path "$skill\assets\base.vsdx"
python -c "import lxml.etree as ET; print(ET.LXML_VERSION)"
```

在 Codex 桌面客户端新建本地对话，发送以下测试请求。

> 请使用 $draw-visio 绘制“开始 → 处理 → 结束”的流程图，保存为 test.vsdx。

在 Visio 中打开 test.vsdx，检查三个节点的文字是否可编辑，拖动中间节点后检查两条连接线是否仍与节点相连。

如果找不到技能，请确认 Codex 任务和 PowerShell 使用同一用户及运行环境，并检查安装目录是否多嵌套了一层。若提示缺少 lxml，请用运行 draw.py 的同一个 Python 解释器执行安装命令。

### 更新

```powershell
git -C "$HOME\.agents\skills\draw-visio" pull --ff-only
```

参见 [OpenAI 技能目录与调用说明](https://developers.openai.com/codex/skills/)。

## 使用

将仓库作为 draw-visio 技能目录安装，保留 scripts、agents 和 assets。Python 3 环境需安装 lxml。

将 SKILL.md 中的 JSON 示例保存为 input.json，运行 `python3 scripts/draw.py input.json output.vsdx`。坐标以左上角为原点，单位为毫米。

Word 或 SVG 插图需由助手先分析并重建为节点和边。脚本仅接收 JSON。复杂布线需人工复核。
