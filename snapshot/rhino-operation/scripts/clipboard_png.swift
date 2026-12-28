// Read only the current clipboard image; never replace an existing output.
import AppKit
import Foundation
if CommandLine.arguments.count != 2 {
    fputs("usage: swift clipboard_png.swift /absolute/output.png\n", stderr)
    exit(2)
}
let target = CommandLine.arguments[1]
if !target.hasPrefix("/") || FileManager.default.fileExists(atPath: target) {
    fputs("Output must be a new absolute file path\n", stderr)
    exit(2)
}
let pb = NSPasteboard.general
if let image = NSImage(pasteboard: pb), let tiff = image.tiffRepresentation,
   let rep = NSBitmapImageRep(data: tiff),
   let png = rep.representation(using: .png, properties: [:]) {
    do {
        try png.write(to: URL(fileURLWithPath: target), options: .withoutOverwriting)
        print("saved \(rep.pixelsWide)x\(rep.pixelsHigh)")
    } catch {
        fputs("Cannot write PNG: \(error)\n", stderr)
        exit(1)
    }
} else {
    fputs("No image on clipboard; run ViewCaptureToClipboard first\n", stderr)
    exit(1)
}
