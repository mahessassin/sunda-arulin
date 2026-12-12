// Gambar contoh untuk README (macOS, CoreText).
// swift specimen.swift <out.png> <weights|compare> <folder_ttf_arulin> <SundaPasangan-Bold.ttf>
import CoreText; import CoreGraphics; import Foundation; import ImageIO; import UniformTypeIdentifiers
let a = CommandLine.arguments
let out = a[1], mode = a[2], dir = a[3], sp = a[4]
func font(_ p: String, _ s: CGFloat) -> CTFont {
  let d = CTFontManagerCreateFontDescriptorsFromURL(URL(fileURLWithPath: p) as CFURL) as! [CTFontDescriptor]
  return CTFontCreateWithFontDescriptor(d[0], s, nil) }
func ui(_ s: CGFloat, bold: Bool = false) -> CTFont { CTFontCreateWithName((bold ? "Helvetica-Bold" : "Helvetica") as CFString, s, nil) }
let ink = CGColor(red: 0.10, green: 0.08, blue: 0.16, alpha: 1), grey = CGColor(red: 0.45, green: 0.44, blue: 0.50, alpha: 1)
let pink = CGColor(red: 0.85, green: 0.25, blue: 0.47, alpha: 1), teal = CGColor(red: 0.07, green: 0.55, blue: 0.55, alpha: 1)
let orange = CGColor(red: 0.95, green: 0.50, blue: 0.12, alpha: 1)
func draw(_ ctx: CGContext, _ t: String, _ f: CTFont, _ x: CGFloat, _ y: CGFloat, _ c: CGColor) {
  let s = NSAttributedString(string: t, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): f,
      NSAttributedString.Key(kCTForegroundColorAttributeName as String): c])
  ctx.textPosition = CGPoint(x: x, y: y); CTLineDraw(CTLineCreateWithAttributedString(s), ctx) }
let W = 1600, H = mode == "weights" ? 1000 : 900
let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red: 1.0, green: 0.975, blue: 0.94, alpha: 1)); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
let Hf = CGFloat(H)
func rule(_ y: CGFloat) {
  ctx.setStrokeColor(CGColor(red: 0.90, green: 0.86, blue: 0.80, alpha: 1)); ctx.setLineWidth(2)
  ctx.stroke(CGRect(x: 80, y: y, width: CGFloat(W) - 160, height: 0)) }
if mode == "weights" {
  draw(ctx, "Sunda Arulin", ui(56, bold: true), 80, Hf - 120, ink)
  draw(ctx, "Aksara Sunda yang bulat dan bergoyang  ·  Playful, bouncy Sundanese script", ui(28), 80, Hf - 170, grey)
  let ws: [(String, String, CGColor)] = [("Regular", "400", teal), ("Bold", "700", pink), ("Black", "900", orange)]
  let texts = ["ᮠᮚᮥ ᮅᮜᮤᮔ᮪, ᮘᮛᮚ!", "ᮞᮙ᮫ᮕᮥᮛᮞᮥᮔ᮪", "ᮞᮥᮔ᮫ᮓ ᮃᮛᮥᮜᮤᮔ᮪"]
  for (i, (n, w, c)) in ws.enumerated() {
    let y = Hf - 360 - CGFloat(i) * 220
    rule(y - 90)
    draw(ctx, "\(n) \(w)", ui(26), 80, y + 10, grey)
    draw(ctx, texts[i], font("\(dir)/SundaArulin-\(n).ttf", 110), 360, y, c)
  }
} else {
  draw(ctx, "Sunda Pasangan Bold", ui(30, bold: true), 360, Hf - 110, grey)
  draw(ctx, "Sunda Arulin Bold", ui(30, bold: true), 1000, Hf - 110, pink)
  let words = [("ᮞᮥᮔ᮫ᮓ", "sunda"), ("ᮃᮊ᮫ᮞᮛ", "aksara"), ("ᮘᮘᮘᮘ", "bababa…"), ("ᮊᮢᮞ ᮙᮔ᮫ᮒᮛᮤ", "krasa mantri")]
  let fn = font(sp, 90), fa = font("\(dir)/SundaArulin-Bold.ttf", 90)
  for (i, (t, l)) in words.enumerated() {
    let y = Hf - 270 - CGFloat(i) * 165
    rule(y - 70)
    draw(ctx, l, ui(28), 80, y + 10, grey)
    draw(ctx, t, fn, 360, y, ink)
    draw(ctx, t, fa, 1000, y, ink)
  }
}
let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: out) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(d, ctx.makeImage()!, nil); CGImageDestinationFinalize(d)
