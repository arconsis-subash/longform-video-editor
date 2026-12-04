// Face pose per sampled frame, using Apple Vision (no Python deps).
// usage: facepose VIDEO OUT.csv [fps=5] [start=0] [end=duration]
// csv: t,faces,yaw,pitch,roll,pupil_l,pupil_r,eye_open,box_x,box_y,box_w,box_h
//   yaw/pitch/roll in degrees (0 = facing the camera), pupil_* = pupil x inside the eye (0.5 = centred),
//   eye_open = eye height / width (small = closed or looking down). Empty fields = not measurable.
import AVFoundation
import Foundation
import Vision

let a = CommandLine.arguments
guard a.count >= 3 else {
    FileHandle.standardError.write("usage: facepose VIDEO OUT.csv [fps] [start] [end]\n".data(using: .utf8)!)
    exit(1)
}
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let fps = a.count > 3 ? Double(a[3])! : 5
let t0 = a.count > 4 ? Double(a[4])! : 0
let t1 = a.count > 5 ? Double(a[5])! : CMTimeGetSeconds(asset.duration)

let gen = AVAssetImageGenerator(asset: asset)
gen.appliesPreferredTrackTransform = true
gen.maximumSize = CGSize(width: 960, height: 960)
let tol = CMTime(seconds: 0.5 / fps, preferredTimescale: 600)
gen.requestedTimeToleranceBefore = tol
gen.requestedTimeToleranceAfter = tol

func deg(_ n: NSNumber?) -> String { n.map { String(format: "%.1f", $0.doubleValue * 180 / .pi) } ?? "" }

func pupil(_ eye: VNFaceLandmarkRegion2D?, _ p: VNFaceLandmarkRegion2D?) -> String {
    guard let e = eye?.normalizedPoints, let q = p?.normalizedPoints.first, e.count > 2 else { return "" }
    let xs = e.map { $0.x }
    let lo = xs.min()!, hi = xs.max()!
    return hi - lo > 0 ? String(format: "%.3f", (q.x - lo) / (hi - lo)) : ""
}

func openness(_ eye: VNFaceLandmarkRegion2D?) -> Double? {
    guard let e = eye?.normalizedPoints, e.count > 2 else { return nil }
    let xs = e.map { $0.x }, ys = e.map { $0.y }
    let w = xs.max()! - xs.min()!
    return w > 0 ? Double((ys.max()! - ys.min()!) / w) : nil
}

var out = "t,faces,yaw,pitch,roll,pupil_l,pupil_r,eye_open,box_x,box_y,box_w,box_h\n"
var t = t0
while t <= t1 {
    let time = CMTime(seconds: t, preferredTimescale: 600)
    if let img = try? gen.copyCGImage(at: time, actualTime: nil) {
        // revision 3 gives continuous yaw/pitch/roll; landmarks then refine the same faces
        let rect = VNDetectFaceRectanglesRequest()
        rect.revision = VNDetectFaceRectanglesRequestRevision3
        let h = VNImageRequestHandler(cgImage: img)
        try? h.perform([rect])
        let req = VNDetectFaceLandmarksRequest()
        req.inputFaceObservations = rect.results ?? []
        try? h.perform([req])
        let poses = rect.results ?? []
        let faces = req.results ?? []
        if let f = faces.max(by: { $0.boundingBox.width < $1.boundingBox.width }) {
            let lm = f.landmarks
            let op = [openness(lm?.leftEye), openness(lm?.rightEye)].compactMap { $0 }
            let eo = op.isEmpty ? "" : String(format: "%.3f", op.reduce(0, +) / Double(op.count))
            let b = f.boundingBox
            // pose from the matching revision-3 rectangle (landmark observations carry a coarse one)
            let pose = poses.min(by: { abs($0.boundingBox.midX - b.midX) < abs($1.boundingBox.midX - b.midX) }) ?? f
            out += String(format: "%.2f,%d,", t, faces.count) +
                "\(deg(pose.yaw)),\(deg(pose.pitch)),\(deg(pose.roll)),\(pupil(lm?.leftEye, lm?.leftPupil)),\(pupil(lm?.rightEye, lm?.rightPupil)),\(eo)," +
                String(format: "%.3f,%.3f,%.3f,%.3f\n", b.origin.x, b.origin.y, b.width, b.height)
        } else {
            out += String(format: "%.2f,0,,,,,,,,,,\n", t)
        }
    }
    t += 1 / fps
}
try! out.write(toFile: a[2], atomically: true, encoding: .utf8)
