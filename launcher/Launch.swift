import AppKit
import Foundation

let bundleID = "com.openai.codex"
let port = 9335
let chinese = Locale.preferredLanguages.first?.hasPrefix("zh") == true
func tr(_ zh: String, _ en: String) -> String { chinese ? zh : en }

struct Failure: LocalizedError {
  let message: String
  init(_ message: String) { self.message = message }
  var errorDescription: String? { message }
}

@MainActor
func alert(_ message: String, restart: Bool = false) -> Bool {
  let app = NSApplication.shared
  app.setActivationPolicy(.accessory)
  app.activate(ignoringOtherApps: true)
  let alert = NSAlert()
  alert.messageText = tr("Codex 赛博朋克", "Noir Signal Grid")
  alert.informativeText = message
  alert.addButton(withTitle: restart ? tr("保留当前会话", "Keep session") : tr("知道了", "OK"))
  if restart { alert.addButton(withTitle: tr("重启并加载主题", "Restart and apply")) }
  return alert.runModal() == .alertSecondButtonReturn
}

func listeners(pid: pid_t? = nil) throws -> [String] {
  let p = Process()
  let pipe = Pipe()
  p.executableURL = URL(fileURLWithPath: "/usr/sbin/lsof")
  p.arguments =
    ["-nP", "-a"] + (pid.map { ["-p", String($0)] } ?? []) + [
      "-iTCP:\(port)", "-sTCP:LISTEN", "-Fpn",
    ]
  p.standardOutput = pipe
  try p.run()
  let output = pipe.fileHandleForReading.readDataToEndOfFile()
  p.waitUntilExit()
  guard p.terminationStatus == 0 || p.terminationStatus == 1 else { throw Failure("lsof failed") }
  return String(decoding: output, as: UTF8.self).split(separator: "\n").map(String.init)
}

// An app helper may inherit the same descriptor. Check the main process itself.
func ownsPort(_ pid: pid_t) throws -> Bool {
  let fields = try listeners(pid: pid)
  return fields.first == "p\(pid)" && fields.filter { $0.hasPrefix("n") } == ["n127.0.0.1:\(port)"]
}

@MainActor
func desktop(probe: Bool) async throws -> NSRunningApplication? {
  let existing = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID).first {
    !$0.isTerminated
  }
  guard
    let url = existing?.bundleURL
      ?? NSWorkspace.shared.urlForApplication(withBundleIdentifier: bundleID),
    Bundle(url: url)?.bundleIdentifier == bundleID
  else {
    throw Failure(tr("请先安装 Codex 桌面端。", "Install the Codex desktop app first."))
  }
  let occupied = Failure(
    tr("本机端口 9335 已被占用，未更改当前会话。", "Local port 9335 is in use. The current session was left intact.")
  )
  if let app = existing, try ownsPort(app.processIdentifier) { return app }
  if probe { throw Failure("No running Codex renderer on the expected local port") }
  guard try listeners().isEmpty else { throw occupied }
  if let app = existing {
    if !alert(
      tr(
        "加载主题需要重启 Codex，可能中断任务。也可以稍后退出 Codex 再点此图标。",
        "Loading the theme requires a restart and may interrupt tasks. You can also quit Codex later and reopen it with this launcher."
      ), restart: true)
    {
      app.activate(options: [])
      return nil
    }
    guard app.terminate() else { throw Failure(tr("无法正常退出 Codex。", "Codex declined to quit.")) }
    for _ in 0..<180 {
      if app.isTerminated { break }
      try await Task.sleep(nanoseconds: 250_000_000)
    }
    guard app.isTerminated else {
      throw Failure(tr("Codex 仍在运行，已取消重启。", "Codex is still running. Restart cancelled."))
    }
  }
  guard try listeners().isEmpty else { throw occupied }
  let config = NSWorkspace.OpenConfiguration()
  config.arguments = ["--remote-debugging-address=127.0.0.1", "--remote-debugging-port=\(port)"]
  let app = try await NSWorkspace.shared.openApplication(at: url, configuration: config)
  for _ in 0..<90 {
    if app.isTerminated { break }
    if try ownsPort(app.processIdentifier) { return app }
    try await Task.sleep(nanoseconds: 400_000_000)
  }
  throw Failure(
    tr(
      "Codex 未开启本机主题接口。请检查桌面端版本。",
      "Codex did not open the local theme endpoint. Check the desktop version."))
}

@main
struct Launcher {
  @MainActor static func main() async {
    let args = Array(CommandLine.arguments.dropFirst())
    let check = args.contains("--check")
    let probe = args.contains("--probe")
    do {
      let source = try Renderer.source()
      if check {
        print("OK: bundled CSS and logo controller, \(source.utf8.count) bytes")
        return
      }
      let folder = try FileManager.default.url(
        for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true
      ).appendingPathComponent("NoirSignal")
      try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
      let lock = open(folder.appendingPathComponent("launch.lock").path, O_CREAT | O_RDWR, 0o600)
      guard lock >= 0 else { throw Failure("Cannot open launcher lock") }
      defer { close(lock) }
      guard flock(lock, LOCK_EX | LOCK_NB) == 0 else { return }
      guard let app = try await desktop(probe: probe) else { return }
      try await Renderer().load(pid: app.processIdentifier, source: source, probe: probe)
      if !probe { app.activate(options: []) }
    } catch {
      if check || probe {
        print(error.localizedDescription)
      } else {
        _ = alert(error.localizedDescription)
      }
      exit(1)
    }
  }
}
