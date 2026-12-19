import Foundation

// Only use the desktop app's loopback endpoint, including on redirects.
private final class LocalOnly: NSObject, URLSessionTaskDelegate {
  func urlSession(
    _ session: URLSession, task: URLSessionTask,
    willPerformHTTPRedirection response: HTTPURLResponse,
    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void
  ) {
    completionHandler(nil)
  }
}

final class Renderer {
  private struct Target: Decodable {
    let type: String
    let url: String
    let webSocketDebuggerUrl: URL?
  }
  private let session: URLSession
  private let failure = Failure(
    tr(
      "无法验证主题。请稍后再点启动器，或退出后用原图标打开。",
      "Could not verify the theme. Retry the launcher, or quit and use the original app icon."))
  init() {
    let c = URLSessionConfiguration.ephemeral
    c.connectionProxyDictionary = [:]
    c.httpCookieStorage = nil
    c.timeoutIntervalForRequest = 4
    c.timeoutIntervalForResource = 15
    session = URLSession(configuration: c, delegate: LocalOnly(), delegateQueue: nil)
  }
  static func source() throws -> String {
    func read(_ ext: String) throws -> String {
      guard let url = Bundle.main.url(forResource: "theme", withExtension: ext) else {
        throw Failure("Missing theme.\(ext)")
      }
      return try String(contentsOf: url, encoding: .utf8)
    }
    let css = try read("css")
    let js = try read("js")
    guard css.contains("data-codexthemes-theme=\"noir-signal-grid\""),
      js.contains("createAnimation")
    else { throw Failure("Invalid theme resources") }
    let encoded = String(decoding: try JSONEncoder().encode(css), as: UTF8.self)
    return "\(js)(\(encoded))"
  }

  private func pages() async throws -> [URL] {
    let endpoint = URL(string: "http://127.0.0.1:\(port)/json/list")!
    let (data, response) = try await session.data(from: endpoint)
    guard (response as? HTTPURLResponse)?.statusCode == 200 else { throw failure }
    return try JSONDecoder().decode([Target].self, from: data).compactMap { target in
      guard target.type == "page", target.url.hasPrefix("app://"),
        let ws = target.webSocketDebuggerUrl, ws.scheme == "ws", ws.host == "127.0.0.1",
        ws.port == port, ws.user == nil, ws.password == nil, ws.path.hasPrefix("/devtools/page/")
      else { return nil }
      return ws
    }
  }

  private func apply(_ url: URL, source: String, probe: Bool) async throws {
    let socket = session.webSocketTask(with: url)
    socket.resume()
    defer { socket.cancel(with: .normalClosure, reason: nil) }
    let timeout = Task {
      try await Task.sleep(nanoseconds: 12_000_000_000)
      socket.cancel(with: .goingAway, reason: nil)
    }
    defer { timeout.cancel() }
    var sequence = 0
    func command(_ method: String, _ params: [String: Any]) async throws -> [String: Any] {
      sequence += 1
      let payload: [String: Any] = ["method": method, "params": params, "id": sequence]
      let data = try JSONSerialization.data(withJSONObject: payload)
      try await socket.send(.string(String(decoding: data, as: UTF8.self)))
      while true {
        let message = try await socket.receive()
        guard case .string(let text) = message,
          let dict = try JSONSerialization.jsonObject(with: Data(text.utf8)) as? [String: Any],
          dict["id"] as? Int == sequence
        else { continue }
        guard let result = dict["result"] as? [String: Any], result["exceptionDetails"] == nil
        else { throw failure }
        return result
      }
    }
    func evaluate(_ expression: String) async throws -> Bool {
      let reply = try await command(
        "Runtime.evaluate", ["expression": expression, "returnByValue": true])
      return (reply["result"] as? [String: Any])?["value"] as? Bool == true
    }
    let ready = "location.protocol==='app:' && document.readyState!=='loading' && !!document.head"
    for _ in 0..<50 {
      if try await evaluate(ready) { break }
      try await Task.sleep(nanoseconds: 150_000_000)
    }
    guard try await evaluate(ready) else { throw failure }
    if probe { return }
    let active =
      "document.documentElement.dataset.codexthemesTheme==='noir-signal-grid' && !!document.getElementById('codexthemes-runtime-style')?.sheet?.cssRules.length && !!globalThis.__codexThemesRuntime?.homeAnimation"
    if try await evaluate(active) { return }
    guard try await evaluate(source) else { throw failure }
    // Restore styling after a page reload while this desktop session is open.
    let initScript =
      "if(location.protocol==='app:'){document.addEventListener('DOMContentLoaded',()=>{\(source)}, {once:true})}"
    _ = try await command("Page.addScriptToEvaluateOnNewDocument", ["source": initScript])
    guard
      try await evaluate(
        "document.documentElement.dataset.codexthemesTheme==='noir-signal-grid' && !!document.getElementById('codexthemes-runtime-style')?.sheet?.cssRules.length"
      )
    else { throw failure }
  }
  func load(pid: pid_t, source: String, probe: Bool) async throws {
    defer { session.invalidateAndCancel() }
    for _ in 0..<60 {
      guard try ownsPort(pid) else { throw failure }
      if let urls = try? await pages(), !urls.isEmpty {
        for url in urls {
          guard try ownsPort(pid) else { throw failure }
          try await apply(url, source: source, probe: probe)
        }
        if probe { print("OK: \(urls.count) desktop page(s) ready. No styles changed.") }
        return
      }
      try await Task.sleep(nanoseconds: 250_000_000)
    }
    throw failure
  }
}
