import AppKit
import WebKit

// Run in a throwaway view using the unpacked release's own assets.
@main
struct SmokeTest {
  @MainActor static func main() async {
    do { try await test() } catch {
      print(error as NSError)
      exit(1)
    }
  }
  @MainActor static func test() async throws {
    _ = NSApplication.shared
    let resources = URL(fileURLWithPath: CommandLine.arguments[1])
    let css = try String(contentsOf: resources.appendingPathComponent("theme.css"), encoding: .utf8)
    let js = try String(contentsOf: resources.appendingPathComponent("theme.js"), encoding: .utf8)
    let view = WKWebView(frame: NSRect(x: 0, y: 0, width: 900, height: 600))
    let rules: Int = try await withCheckedThrowingContinuation { continuation in
      view.callAsyncJavaScript(
        """
        document.body.innerHTML = '<main data-app-shell-main-surface><div data-composer-placement="home"></div><div data-testid="home-icon"><div><svg></svg></div></div></main>';
        const svg = document.querySelector('svg');
        const player = { isLoaded:true, isPaused:false, loop:false,
          play(){this.isPaused=false}, pause(){this.isPaused=true} };
        svg.__reactFiber$test = {
          memoizedProps:{autoplay:true,animationData:{},animation:'hello'},
          memoizedState:{memoizedState:{current:player}}
        };
        const install = (function(location,matchMedia){
          return (\(js));
        })({protocol:'app:'},()=>({matches:false,addEventListener(){},removeEventListener(){}}));
        if (!install(css) || !player.loop) throw Error('Native loop missing');
        const controller=globalThis.__codexThemesRuntime;
        if (!install(css) || document.querySelectorAll('#codexthemes-runtime-style').length!==1 ||
            controller!==globalThis.__codexThemesRuntime) throw Error('Duplicate theme');
        document.documentElement.dataset.reducedMotion='true';
        await Promise.resolve();
        if (!player.isPaused) throw Error('Reduced motion ignored');
        document.documentElement.dataset.reducedMotion='false';
        await Promise.resolve();
        if (player.isPaused) throw Error('Playback did not resume');
        controller.homeAnimation.dispose();
        if (player.loop) throw Error('Original state missing');
        return document.querySelector('#codexthemes-runtime-style').sheet.cssRules.length;
        """, arguments: ["css": css], in: nil, in: .page
      ) { result in
        switch result {
        case .success(let value): continuation.resume(returning: value as? Int ?? 0)
        case .failure(let error): continuation.resume(throwing: error)
        }
      }
    }
    guard rules > 0 else {
      print("Missing stylesheet")
      exit(1)
    }
    print("OK: \(rules) CSS rules, native player fixture, repeat launch, Reduce Motion, cleanup")
  }
}
