# Noir Signal Grid · 赛博朋克

[简体中文](README.md) · [Live preview](https://kunll.github.io/noir-signal-grid/) · [Video](#video-preview) · [macOS launcher](#macos-launcher) · [CodexThemes listing](https://codexthemes.ai/themes/noir-signal-grid) · [Download v1.0.15](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.15/noir-signal-grid-1.0.15.codex-theme)

A dark theme for the Codex desktop app. A near-black grid, muted red bevels, icy cyan focus states, and touches of warning yellow draw inspiration from the terminals in Cyberpunk 2077. Verified on macOS.

[![Noir Signal Grid in a sample Codex workspace](assets/preview.png)](https://kunll.github.io/noir-signal-grid/)

Click the image to open the interactive preview. Press `1–7` to switch scenes and `H` to show or hide the preview bar. Conversations and usage figures are simulated.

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

- Red and cyan traces follow the grid and fade behind the conversation. While Codex is working, they move three times as fast and appear twice as often. The two states crossfade.
- The conversation timeline, summary panel, sidebar, scrollbars, and composer share the same beveled shapes and palette.
- The theme respects the system Reduce Motion setting.

## macOS launcher

<img src="assets/launcher.png" width="72" alt="Noir Signal Grid launcher icon">

[Download the universal macOS ZIP](https://github.com/KunLL/noir-signal-grid/releases/download/v1.0.15/Noir-Signal-Grid-Launcher-1.0.15-macOS-universal.zip) · [Source and build instructions](launcher/README.md)

Requires macOS 13 or later and a compatible Codex desktop app. The ZIP includes Apple silicon and Intel binaries, the v1.0.15 theme and automatic looping of the native new-chat logo. No separate theme installation or Node.js is required.

1. Unzip and move `Codex 赛博朋克.app` to Applications. Drag it to the Dock.
2. Open the new icon. If Codex is already running normally, save your work before accepting a restart.
3. To return to the default appearance, fully quit the desktop app and use its original icon. Delete the launcher to uninstall it.

The launcher exits after applying the theme. The desktop app keeps a debugging endpoint open on `127.0.0.1:9335` until it quits. Other local processes may be able to read or control app pages through it. Use only on a trusted Mac. The app is ad hoc signed and has not been notarized by Apple. If macOS blocks it, you can build from source using the instructions above.

## Install via CodexThemes

Paste the following prompt into Codex. The theme ID is `noir-signal-grid`.

```text
Use the official $codex-theme-installer from https://codexthemes.ai/SKILL.md to install Noir Signal Grid (noir-signal-grid) from CodexThemes, then apply it with $codex-theme-switcher. Let me know first if the desktop app needs to restart.
```

This repository also contains the same installable package published on CodexThemes. To edit the theme, start with [theme.css](theme.css) and [theme.json](theme.json). Ask Codex to apply the absolute path of your local checkout with the official switcher.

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

## Credits

Noir Signal independently implemented the public edition. The early palette explored ideas from [GitHub Noir by yu](https://codexthemes.ai/themes/github-noir). The cover uses sample workspace content. This is a community theme.
