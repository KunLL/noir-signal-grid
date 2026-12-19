# Codex 赛博朋克 · macOS Launcher

[中文使用说明](../README.md#macos-启动器) · [English instructions](../README.en.md#macos-launcher)

## 从源码构建

在装有 Xcode 和 macOS SDK 的 Mac 上，从仓库根目录运行下列命令。构建使用 Swift、AppKit、Foundation 和系统命令，无需下载第三方依赖。

```sh
./launcher/build.sh
./launcher/test.sh
```

构建产物在 `launcher/build/`。脚本从仓库读取版本号、主题 CSS 和 Logo 控制器，绘制图标，合并 arm64 和 x86_64 可执行文件，再对应用做本地签名并打包。测试从 ZIP 解压，核对签名、架构和资源，再用独立 WebKit 页面模拟原生播放器，检查重复加载、动画循环、减少动态效果和清理。

如果桌面端已通过启动器打开，可运行 `./launcher/test.sh --probe`。它还会检查运行中的桌面端是否有就绪页面，不会加载新样式或重启应用。

## Build from source

Run the two commands above from the repository root on a Mac with Xcode and the macOS SDK. The build uses system tools and has no third-party dependencies. It reads the version from `theme.json`, bundles the CSS and logo controller, renders the icon and produces an ad hoc signed universal ZIP in `launcher/build/`.

The test extracts the ZIP, verifies the signature, architectures and resources, then checks repeated loading, looping, Reduce Motion and cleanup in an isolated WebKit page with a simulated native player. If the desktop app is already running through the launcher, `./launcher/test.sh --probe` also checks page readiness without changing styles or restarting the app.

## 工作原理 · How it works

- `Launch.swift` 检查桌面端与本机端口的归属。普通启动的会话需要用户确认才会重启。启动器完成加载后退出。
- `Renderer.swift` 只连接桌面端的 `127.0.0.1:9335`，给当前应用页面加载样式。新开窗口如未套用主题，可再次点击启动器。
- `theme.js` 复用桌面端的原生动画播放器。应用升级若改变了播放器或页面结构，自动循环或样式可能失效。

The launcher checks that the desktop process owns the local endpoint, asks before restarting an existing session and exits after applying the theme. It targets current app pages on `127.0.0.1:9335`. Run it again if a new window needs styling. Updates to the desktop app can change the page structure or the native player and affect styling or autoplay.
