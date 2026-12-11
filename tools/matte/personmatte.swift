// Streaming person matte with Apple Vision (VNGeneratePersonSegmentationRequest).
// usage: personmatte W H OW OH [accurate|balanced|fast]
//   stdin : raw BGRA frames, W x H (e.g. from ffmpeg -f rawvideo -pix_fmt bgra)
//   stdout: raw gray8 mattes, OW x OH, one per input frame, same order (white = person)
import Foundation
import Vision
import CoreImage
import CoreVideo

let a = CommandLine.arguments
guard a.count >= 5, let W = Int(a[1]), let H = Int(a[2]), let OW = Int(a[3]), let OH = Int(a[4]) else {
    FileHandle.standardError.write("usage: personmatte W H OW OH [accurate|balanced|fast]\n".data(using: .utf8)!)
    exit(1)
}
let q = a.count > 5 ? a[5] : "accurate"
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = q == "fast" ? .fast : (q == "balanced" ? .balanced : .accurate)
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let seq = VNSequenceRequestHandler()
let ctx = CIContext(options: [.workingColorSpace: NSNull(), .outputColorSpace: NSNull()])
let inStream = FileHandle.standardInput
let out = FileHandle.standardOutput
let frameBytes = W * H * 4
var outBuf = [UInt8](repeating: 0, count: OW * OH)
var pb: CVPixelBuffer?
CVPixelBufferCreate(nil, W, H, kCVPixelFormatType_32BGRA,
                    [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &pb)
let buf = pb!
var n = 0
while true {
    var data = Data()
    while data.count < frameBytes {
        let chunk = inStream.readData(ofLength: frameBytes - data.count)
        if chunk.isEmpty { break }
        data.append(chunk)
    }
    if data.count < frameBytes { break }
    CVPixelBufferLockBaseAddress(buf, [])
    let dst = CVPixelBufferGetBaseAddress(buf)!
    let bpr = CVPixelBufferGetBytesPerRow(buf)
    data.withUnsafeBytes { (src: UnsafeRawBufferPointer) in
        for y in 0..<H { memcpy(dst + y * bpr, src.baseAddress! + y * W * 4, W * 4) }
    }
    CVPixelBufferUnlockBaseAddress(buf, [])
    var ok = false
    do { try seq.perform([req], on: buf); ok = true } catch {}
    if ok, let m = req.results?.first?.pixelBuffer {
        var ci = CIImage(cvPixelBuffer: m)
        ci = ci.transformed(by: CGAffineTransform(scaleX: CGFloat(OW) / ci.extent.width,
                                                  y: CGFloat(OH) / ci.extent.height))
        outBuf.withUnsafeMutableBytes { p in
            ctx.render(ci, toBitmap: p.baseAddress!, rowBytes: OW, bounds: CGRect(x: 0, y: 0, width: OW, height: OH),
                       format: .L8, colorSpace: nil)
        }
        if n == 0 {
            FileHandle.standardError.write("native matte \(CVPixelBufferGetWidth(m))x\(CVPixelBufferGetHeight(m))\n".data(using: .utf8)!)
        }
    } else {
        for i in 0..<outBuf.count { outBuf[i] = 0 }   // no person: all backdrop
    }
    out.write(Data(outBuf))
    n += 1
}
