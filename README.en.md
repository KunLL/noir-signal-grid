# Noir Signal Grid · 赛博朋克

[简体中文](README.md) · [Live preview](https://kunll.github.io/noir-signal-grid/) · [Video](#video-preview) · [macOS launcher](#macos-launcher) · [Windows shortcut](#windows-shortcut) · [Theme tuning skill](#theme-tuning-skill) · [CodexThemes listing](https://codexthemes.ai/themes/noir-signal-grid) · [Download v1.0.17](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/noir-signal-grid-1.0.17.codex-theme)

A dark theme for the Codex desktop app on macOS and Windows. A near-black grid, muted red bevels, icy cyan focus states, and touches of warning yellow draw inspiration from the terminals in Cyberpunk 2077.

[![Noir Signal Grid in a sample Codex workspace](assets/preview.png)](https://kunll.github.io/noir-signal-grid/)

[Try the adaptive background](https://kunll.github.io/noir-signal-grid/#flow) · [Add menu](https://kunll.github.io/noir-signal-grid/#plus) · [Slash commands](https://kunll.github.io/noir-signal-grid/#slash) · [Icon gallery](https://kunll.github.io/noir-signal-grid/#icons)

Click the model name in the popover and choose a model. Drag the slider to change reasoning effort. With GPT-6.3 Astra, click `∞` for Persistent. Toggle the activity button in the top bar to compare with idle. Use `1–7` for scenes, `H` for the preview bar, `+` or `/` for composer menus, `⌘K` or `Ctrl+K` for search, and `I` for the icons. The preview uses sample data.

## Video preview

<p align="center">
  <a href="https://kunll.github.io/noir-signal-grid/videos/Noir-Signal-Grid-en.mp4?v=2">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="assets/preview-en.jpg">
      <img src="assets/preview-en.gif" width="384" alt="Noir Signal Grid trailer showing the animated grid, message history, and reasoning slider">
    </picture>
  </a>
  <br>
  <a href="https://kunll.github.io/noir-signal-grid/videos/Noir-Signal-Grid-en.mp4?v=2">▶ Watch the full English trailer (24 seconds, with music)</a>
</p>

## Design

- The selected model and reasoning effort control both the number and speed of moving traces. The preview covers 53 combinations across nine sample models. Higher effort makes the lines denser and faster. They dim behind the conversation.
- Transitions are smooth and the original idle animation returns when the task ends. In the background preview, 1× means idle. Density refers to the full grid. Both readings describe the animation only.
- CSS reads the model and effort markers on the composer. No extra script runs. Available settings depend on your Codex installation. Older renderers keep the original idle and working animations.
- The [icon gallery](https://kunll.github.io/noir-signal-grid/#icons) includes 103 original designs. Curves distinguish Git branches from merges. Pull requests keep the live check indicators from Codex. Chat icons pair signal arcs with a waveform.
- The `+` and `/` menus, dialogs, and keycaps share beveled edges. Ultra and Persistent have distinct color accents. Native macOS context menus stay unchanged.
- The conversation timeline, summary panel, sidebar, scrollbars, and composer share the same beveled shapes and palette.
- The theme respects the system Reduce Motion setting.

## macOS launcher

<img src="assets/launcher.png" width="72" alt="Noir Signal Grid launcher icon">

[Download the universal macOS ZIP](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/Noir-Signal-Grid-Launcher-1.0.17-macOS-universal.zip) · [Source and build instructions](launcher/README.md)

Requires macOS 13 or later and a compatible Codex desktop app. The ZIP includes Apple silicon and Intel binaries, the v1.0.17 theme and automatic looping of the native new-chat logo. No separate theme installation or Node.js is required.

1. Unzip and move `Codex 赛博朋克.app` to Applications. Drag it to the Dock.
2. Open the new icon. If Codex is already running normally, save your work before accepting a restart.
3. To return to the default appearance, fully quit the desktop app and use its original icon. Delete the launcher to uninstall it.

The launcher exits after applying the theme. The desktop app keeps a debugging endpoint open on `127.0.0.1:9335` until it quits. Other local processes may be able to read or control app pages through it. Use only on a trusted Mac. The app is ad hoc signed and has not been notarized by Apple. If macOS blocks it, you can build from source using the instructions above.

## Windows shortcut

[Download the Windows ZIP](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.17/Noir-Signal-Grid-Launcher-1.0.17-Windows.zip) · [Checksum](https://github.com/KunLL/noir-signal-grid/releases/tag/v1.0.17) · [Build instructions](launcher/README.md#windows-打包--windows-build)

Requires the Microsoft Store edition of Codex. The ZIP includes x64 and ARM64 runtimes, the theme, and the CodexThemes switcher. The launcher previously loaded the theme on Windows x64 with Codex `26.1215.5372.0`. The v1.0.17 archive passed file checks. A Windows launch test is still pending.

1. Verify the SHA-256 on the release page, extract the ZIP and double-click `Install.cmd`.
2. Fully quit any normally launched Codex session and double-click **Codex 赛博朋克** on the desktop. Click the shortcut again to bring the themed window forward.

If Windows marks the verified ZIP as downloaded, use **Unblock** in its Properties before extracting again and follow your device's script execution policy. The installer adds the theme to your user library and creates the desktop shortcut with the project's icon.

The new-chat logo uses Codex's native hover animation on Windows. Local processes may be able to access the debugging endpoint during the themed session. Use the shortcut on a trusted PC. To restore the default appearance, fully quit Codex and open its original icon.

## Install via CodexThemes

Paste the following prompt into Codex. The theme ID is `noir-signal-grid`.

```text
Use the official $codex-theme-installer from https://codexthemes.ai/SKILL.md to install Noir Signal Grid (noir-signal-grid) from CodexThemes, then apply it with $codex-theme-switcher. Let me know first if the desktop app needs to restart.
```

This repository also contains the same installable package published on CodexThemes. To edit the theme, start with [theme.css](theme.css) and [theme.json](theme.json). Ask Codex to apply the absolute path of your local checkout with the official switcher.

## Theme tuning skill

You can skip this step if you just want to use the theme. [codex-theme-tuner](skills/codex-theme-tuner/SKILL.md) helps you diagnose styling issues from screenshots, refine icons, menus and animations, and check that the HTML preview and install package match the theme source. The skill files are in Chinese. You can use English prompts.

**Install** this optional skill by sending the following prompt to Codex.

```text
Use $skill-installer to install codex-theme-tuner from https://github.com/KunLL/noir-signal-grid/tree/main/skills/codex-theme-tuner
```

For a manual install, copy the [entire codex-theme-tuner folder](skills/codex-theme-tuner) into `$CODEX_HOME/skills/`. The default entry point is `~/.codex/skills/codex-theme-tuner/SKILL.md`. Back up any local edits before replacing an existing copy.

**Refine icons from a screenshot.** You can use `$codex-theme-tuner` in your next message after installation. Open your local theme project, attach a screenshot and send this prompt.

```text
Use $codex-theme-tuner to make the draft, closed and merged PR icons in my screenshot distinguishable at 14 px and 16 px. Show a side-by-side preview first. Hold off on applying or publishing changes.
```

**Check the preview.** Open Codex at the root of this repository and send this prompt.

```text
Use $codex-theme-tuner to compare the theme CSS embedded in docs/index.html with theme.css. Report any differences without editing files.
```

## Customize the new-chat logo animation

The standalone CodexThemes package uses Codex's native hover animation. Autoplay and looping require additional logic in a local theme loader. Paste this prompt into Codex and adjust the padding and playback settings to taste.

```text
Starting with my installed Noir Signal Grid theme (noir-signal-grid), change only the logo beside the new-chat heading.

- Center the logo in its beveled frame. Keep about 3 px of padding on each side throughout playback.
- Play the complete native Codex hover animation when a new chat opens. Loop it smoothly using the original player, keyframes, and playback speed.
- Show a static logo at the same size when Reduce Motion is enabled.
- Check how the theme is loaded first. If the loader supports CSS only, keep native hover playback and explain why autoplay is unavailable. Leave the Codex application files intact.
- Verify autoplay without hovering, the loop boundary, and clearance around the logo after applying the change locally.
```

For a size-only change, use “Set the logo padding to 4 px and keep hover playback.”

## Editing the background animation

Developers can adjust the mapping in [tools/generate_traces.py](tools/generate_traces.py). Run `python3 tools/generate_traces.py` from the repository root to regenerate the theme and preview CSS. Add `--check` to verify that they match. Installing and using the theme requires no Python.

## Credits

Noir Signal independently implemented the public edition. The early palette explored ideas from [GitHub Noir by yu](https://codexthemes.ai/themes/github-noir). The cover uses sample workspace content. This is a community theme.
