# 赛博朋克 · Noir Signal Grid

[English](README.en.md) · [在线预览](https://kunll.github.io/noir-signal-grid/) · [宣传视频](#宣传视频) · [macOS 启动器](#macos-启动器) · [Windows 启动快捷方式](#windows-启动快捷方式) · [主题调校 Skill](#主题调校-skill) · [CodexThemes 原条目](https://codexthemes.ai/themes/noir-signal-grid) · [下载 v1.0.17](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/noir-signal-grid-1.0.17.codex-theme)

面向 Codex 桌面端的暗色主题。冷黑网格、暗红切角、冰青焦点和少量警戒黄，灵感来自《赛博朋克 2077》的终端界面。支持 macOS 和 Windows。

[![赛博朋克主题的示例工作区](assets/preview.png)](https://kunll.github.io/noir-signal-grid/)

[试用分档背景](https://kunll.github.io/noir-signal-grid/#flow) · [添加菜单](https://kunll.github.io/noir-signal-grid/#plus) · [斜杠命令](https://kunll.github.io/noir-signal-grid/#slash) · [图标预览](https://kunll.github.io/noir-signal-grid/#icons)

在「纯背景」里，点弹窗中的模型名选择模型，拖动滑块调节推理强度。GPT-6.3 Astra 还可以点 `∞` 进入 Persistent。点顶栏「工作中」对比空闲效果。按 `1–7` 切换场景，`H` 显示或隐藏预览栏。按 `+` 或 `/` 打开输入菜单，`⌘K` 或 `Ctrl+K` 搜索，`I` 查看图标。预览使用示例数据。

## 宣传视频

<p align="center">
  <a href="https://kunll.github.io/noir-signal-grid/videos/Noir-Signal-Grid-zh.mp4?v=2">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="assets/preview-zh.jpg">
      <img src="assets/preview-zh.gif" width="384" alt="赛博朋克主题中文版宣传片，展示动态网格、会话回溯和推理滑块">
    </picture>
  </a>
  <br>
  <a href="https://kunll.github.io/noir-signal-grid/videos/Noir-Signal-Grid-zh.mp4?v=2">▶ 播放中文版完整视频（24 秒，含音乐）</a>
</p>

## 设计

- 工作时，模型和推理强度共同控制红青折线的数量和速度。9 个示例模型共 53 种组合。同一模型的强度越高，线条越密、移动越快，经过正文时会变暗。
- 切换时线条平滑交接，结束任务后恢复原来的空闲动画。「纯背景」以空闲为 1×，显示整幅网格的相对密度和动画速度。数值只描述视觉效果。
- 主题通过 CSS 读取输入框上的模型和强度标记，无需额外脚本。模型与档位以你的 Codex 为准。较旧的渲染器会沿用工作和空闲两种动画。
- [图标预览](https://kunll.github.io/noir-signal-grid/#icons)收录 103 个原创图标母版。分支与合并用不同方向的曲线区分，PR 检查沿用 Codex 的实时标记。聊天入口使用收发弧线与声纹。
- `+` 和 `/` 菜单、对话框与快捷键采用切角设计。Ultra 和 Persistent 各有独立的颜色标记。macOS 系统右键菜单保持原样。
- 会话刻度、摘要侧栏、左栏、滚动条和输入框采用统一的切角与配色。
- 支持系统「减少动态效果」设置。

## macOS 启动器

<img src="assets/launcher.png" width="72" alt="Codex 赛博朋克启动器图标">

[下载 macOS 通用版 ZIP](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/Noir-Signal-Grid-Launcher-1.0.17-macOS-universal.zip) · [源码与构建说明](launcher/README.md)

支持 macOS 13 及以上，包含 Apple 芯片和 Intel 两种架构。需已安装兼容的 Codex 桌面端。启动器内置 v1.0.17 主题和新聊天 Logo 自动循环，无需另装主题或 Node.js。

1. 解压后把「Codex 赛博朋克.app」移到「应用程序」，再拖到程序坞。
2. 从新图标启动。若 Codex 已按普通方式运行，请先保存工作，再选择是否重启。
3. 如要恢复默认外观，完全退出桌面端后从原图标打开。卸载时删除启动器即可。

启动器加载完即退出。桌面端运行期间会在 `127.0.0.1:9335` 开放调试接口，其他本机进程也可能通过它读取或控制页面。仅在信任的电脑上使用。ZIP 内的应用采用本地签名，未经 Apple 公证。若 macOS 阻止打开，可按上面的源码说明自行构建。

## Windows 启动快捷方式

[下载 Windows ZIP](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/Noir-Signal-Grid-Launcher-1.0.17-Windows.zip) · [校验值](https://github.com/KunLL/noir-signal-grid/releases/tag/v1.0.17) · [打包说明](launcher/README.md#windows-打包--windows-build)

需要 Microsoft Store 版 Codex 桌面端。ZIP 包含 x64 和 ARM64 运行时、主题及 CodexThemes 切换器。此前已在 Windows x64 上用 Codex `26.1215.5372.0` 验证启动器加载主题。v1.0.17 已核对包内文件，尚未在 Windows 上复测。

1. 核对 Release 上的 SHA-256，解压 ZIP，双击 `Install.cmd`。
2. 完全退出普通启动的 Codex，双击桌面的 **Codex 赛博朋克**。再次点击会打开已加载主题的窗口。

如果 Windows 标记了已核对的 ZIP，可在文件属性中选择「解除锁定」后重新解压。请遵守设备的脚本执行策略。安装脚本会把主题放入用户主题库，并用项目图标创建快捷方式。

Windows 版保留新聊天 Logo 的原生悬停动画。主题会话期间，本机应用可能访问调试接口，仅在信任的电脑上使用。恢复默认外观时，完全退出后从普通图标打开 Codex。

## 通过 CodexThemes 安装

在 Codex 对话中粘贴以下提示词。主题 ID 是 `noir-signal-grid`。

```text
请使用 https://codexthemes.ai/SKILL.md 的官方 $codex-theme-installer，从 CodexThemes 安装「赛博朋克」（noir-signal-grid），并用 $codex-theme-switcher 应用它。如需重启桌面端，请先告诉我。
```

仓库也提供与 CodexThemes 一致的可安装包。想修改主题时，从 [theme.css](theme.css) 和 [theme.json](theme.json) 开始。要加载本地修改，可让 Codex 通过官方切换器应用这个仓库的本地绝对路径。

## 主题调校 Skill

只想使用主题可以跳过这一步。[codex-theme-tuner](skills/codex-theme-tuner/SKILL.md) 可以根据截图定位样式问题，调整图标、菜单和动效，核对主题源码、HTML 预览和安装包。

**安装**　把下面这句话发给 Codex。

```text
请用 $skill-installer 从 https://github.com/KunLL/noir-signal-grid/tree/main/skills/codex-theme-tuner 安装 codex-theme-tuner
```

手动安装时，把 [codex-theme-tuner 整个目录](skills/codex-theme-tuner) 复制到 `$CODEX_HOME/skills/`，默认路径为 `~/.codex/skills/codex-theme-tuner/SKILL.md`。已有同名目录时，先备份自己的修改。

**按截图调图标**　安装后，下一条消息就可以用 `$codex-theme-tuner`。打开本地主题项目，附上截图并发送以下提示词。

```text
用 $codex-theme-tuner 改进截图里的 PR 图标，让草稿、已关闭和已合并三种状态在 14 px 和 16 px 下都能区分。先给我对照预览，暂不应用或发布。
```

**检查预览**　在本仓库根目录打开 Codex，发送以下提示词。

```text
用 $codex-theme-tuner 检查 docs/index.html 内嵌的主题样式和 theme.css 是否一致。只报告差异，不修改文件。
```

## 自定义新聊天 Logo 动画

通过 CodexThemes 安装时，Logo 沿用 Codex 原生的悬停播放。自动循环需要额外的本机主题加载逻辑，适合个人定制。把下面的提示词发给 Codex，并按需要修改留白和播放方式。

```text
请基于我本机安装的「赛博朋克」（noir-signal-grid），只调整新聊天页标题左侧的 Logo。

- 图标在切角方框中居中，四周保留约 3 px 留白，播放时也不要贴边。
- 打开新聊天页就开始完整播放 Codex 原生的悬停动画。播完自然接到下一轮，沿用原生播放器、完整关键帧和播放速度。
- 开启「减少动态效果」时显示同尺寸的静态图标。
- 先检查本机主题加载方式。如果只支持 CSS，请保留原生悬停播放，说明为什么无法自动循环。请勿修改 Codex 应用文件。
- 应用后在本机验证无需悬停即可播放、跨轮衔接和留白。
```

只想改尺寸时，可以删除自动播放要求，保留「把图标四周留白改为 4 px，继续悬停播放」。

## 修改背景动画

开发者可以在 [tools/generate_traces.py](tools/generate_traces.py) 中调整模型、强度与动画的对应关系。在仓库根目录运行 `python3 tools/generate_traces.py` 更新主题和预览中的 CSS，加 `--check` 可检查是否同步。安装和日常使用无需运行它。

## 致谢

公开版由 Noir Signal 独立实现。早期配色探索参考了 yu 的 [GitHub Noir](https://codexthemes.ai/themes/github-noir)。封面用示例内容渲染。主题由社区制作。
