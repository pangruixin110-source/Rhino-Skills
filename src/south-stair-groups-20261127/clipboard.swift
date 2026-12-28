import AppKit
let p=NSPasteboard.general
let image=p.readObjects(forClasses:[NSImage.self],options:nil)!.first as! NSImage
let bitmap=NSBitmapImageRep(data:image.tiffRepresentation!)!
try bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[1]))
