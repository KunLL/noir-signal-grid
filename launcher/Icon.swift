import AppKit

func color(_ c: Int, _ alpha: CGFloat = 1) -> NSColor {
  NSColor(
    srgbRed: CGFloat(c >> 16) / 255, green: CGFloat((c >> 8) & 255) / 255,
    blue: CGFloat(c & 255) / 255, alpha: alpha)
}
func shape(_ v: [CGFloat], _ paint: NSColor, _ width: CGFloat = 0) {
  let p = NSBezierPath()
  p.move(to: NSPoint(x: v[0], y: v[1]))
  for i in stride(from: 2, to: v.count, by: 2) { p.line(to: NSPoint(x: v[i], y: v[i + 1])) }
  if width > 0 {
    p.lineWidth = width
    paint.setStroke()
    p.stroke()
  } else {
    p.close()
    paint.setFill()
    p.fill()
  }
}
let cyan = color(0x65ecf5)
let red = color(0xff5564)
let gold = color(0xffef55)
func render(_ n: Int, _ output: String) {
  let image = NSBitmapImageRep(
    bitmapDataPlanes: nil, pixelsWide: n, pixelsHigh: n, bitsPerSample: 8, samplesPerPixel: 4,
    hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: image)!
  NSGraphicsContext.current!.cgContext.scaleBy(x: CGFloat(n) / 1024, y: CGFloat(n) / 1024)
  let r = NSRect(x: 85, y: 85, width: 854, height: 854)
  let base = NSBezierPath(roundedRect: r, xRadius: 185, yRadius: 185)
  NSGraphicsContext.saveGraphicsState()
  let shadow = NSShadow()
  shadow.shadowColor = color(0x000000, 0.54)
  shadow.shadowOffset = NSSize(width: 0, height: -14)
  shadow.shadowBlurRadius = 27
  shadow.set()
  color(0x070b10).setFill()
  base.fill()
  NSGraphicsContext.restoreGraphicsState()
  base.addClip()
  NSGradient(starting: color(0x192c35), ending: color(0x070a0f))!.draw(in: base, angle: -65)
  if n >= 64 {
    for i in stride(from: 128, through: 896, by: 64) {
      let c = CGFloat(i)
      shape([c, 80, c, 944], color(0x70ddfb, 0.076), 2)
      shape([80, c, 944, c], color(0x70ddfb, 0.076), 2)
    }
  }
  base.lineWidth = 9
  color(0x51727f, 0.8).setStroke()
  base.stroke()
  let border: [CGFloat] = [
    170, 812, 746, 812, 854, 704, 854, 212, 278, 212, 170, 320, 170, 812, 180, 812,
  ]
  shape(border, color(0x07151e, 0.56))
  shape(border, color(0x457180), n > 64 ? 10 : 19)
  shape([170, 605, 170, 320, 278, 212, 425, 212], red, 22)
  shape([603, 812, 746, 812, 854, 704, 854, 548], cyan, 22)
  shape([292, 636, 361, 705, 557, 509, 361, 313, 292, 382, 419, 509], cyan)
  shape([513, 331, 729, 331, 757, 411, 541, 411], gold)
  if n >= 64 {
    for i in 0..<3 {
      let x = CGFloat(560 + i * 55)
      shape([x, 660, x + 34, 660, x + 66, 728, x + 32, 728], red)
    }
    shape([170, 693, 170, 812, 302, 812], color(0x8cc8d8), 12)
    shape([740, 212, 854, 212, 854, 320], color(0x8cc8d8), 12)
  }
  NSGraphicsContext.restoreGraphicsState()
  try! image.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: output))
}
for n in [16, 32, 128, 256, 512] {
  for s in [1, 2] {
    render(n * s, "NoirSignal.iconset/icon_\(n)x\(n)" + (s == 1 ? "" : "@2x") + ".png")
  }
}
