// Person matte with Apple Vision: personmask IN.png OUT_mask.png  (white = person, same size as input)
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1])
guard let ci = CIImage(contentsOf: url) else { fatalError("cannot read \(args[1])") }
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
try VNImageRequestHandler(ciImage: ci, options: [:]).perform([req])
guard let buf = req.results?.first?.pixelBuffer else { fatalError("no person found") }
var m = CIImage(cvPixelBuffer: buf)
m = m.transformed(by: CGAffineTransform(scaleX: ci.extent.width / m.extent.width, y: ci.extent.height / m.extent.height))
let ctx = CIContext()
let cg = ctx.createCGImage(m, from: ci.extent)!
let rep = NSBitmapImageRep(cgImage: cg)
try rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
