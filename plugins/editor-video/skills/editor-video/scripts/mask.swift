import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers
// usage: mask <inDir> <outDir> <mode: person|fg>
let args = CommandLine.arguments
let inDir = URL(fileURLWithPath: args[1]), outDir = URL(fileURLWithPath: args[2]), mode = args[3]
let ctx = CIContext()
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter{$0.hasSuffix(".png")}.sorted()
for (i,f) in files.enumerated() {
  let ci = CIImage(contentsOf: inDir.appendingPathComponent(f))!
  let h = VNImageRequestHandler(ciImage: ci)
  var mask: CIImage
  if mode == "person" {
    let r = VNGeneratePersonSegmentationRequest(); r.qualityLevel = .accurate; r.outputPixelFormat = kCVPixelFormatType_OneComponent8
    try h.perform([r]); mask = CIImage(cvPixelBuffer: r.results!.first!.pixelBuffer)
  } else {
    let r = VNGenerateForegroundInstanceMaskRequest(); try h.perform([r])
    guard let res = r.results?.first else { continue }
    let pb = try res.generateScaledMaskForImage(forInstances: res.allInstances, from: h)
    mask = CIImage(cvPixelBuffer: pb)
  }
  let sx = ci.extent.width/mask.extent.width, sy = ci.extent.height/mask.extent.height
  mask = mask.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
  let cg = ctx.createCGImage(mask, from: ci.extent, format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())!
  let d = CGImageDestinationCreateWithURL(outDir.appendingPathComponent(f) as CFURL, UTType.png.identifier as CFString, 1, nil)!
  CGImageDestinationAddImage(d, cg, nil); CGImageDestinationFinalize(d)
  if i % 100 == 0 { print(i) }
}
