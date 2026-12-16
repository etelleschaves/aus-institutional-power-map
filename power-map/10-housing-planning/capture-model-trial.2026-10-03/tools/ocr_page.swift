#!/usr/bin/env swift
// Local, read-only OCR of one rendered PNG page using Apple's Vision framework.
// Usage: swift ocr_page.swift /absolute/path/to/page.png > /path/to/result.json
// OCR is a discovery aid: verify quotations, dates and names against the image.

import Foundation
import ImageIO
import Vision

struct NormalizedBox: Encodable {
    let x: Double
    let y: Double
    let width: Double
    let height: Double
}

struct RecognizedRegion: Encodable {
    let index: Int
    let text: String
    let confidence: Float
    let boundingBox: NormalizedBox
}

struct PageRecognition: Encodable {
    let schemaVersion = 1
    let engine = "Apple Vision VNRecognizeTextRequest"
    let requestRevision: Int
    let recognitionLevel = "accurate"
    let recognitionLanguages = ["en-US"]
    let usesLanguageCorrection = false
    let coordinateSystem = "normalized image coordinates; origin lower-left; x rightward, y upward"
    let readingOrder = "Vision observation order; not verified document reading order"
    let imageWidth: Int
    let imageHeight: Int
    let observations: [RecognizedRegion]
}

func fail(_ message: String, code: Int32) -> Never {
    let payload = ["error": message]
    if let data = try? JSONSerialization.data(withJSONObject: payload, options: [.sortedKeys]) {
        FileHandle.standardError.write(data)
        FileHandle.standardError.write(Data("\n".utf8))
    }
    exit(code)
}

guard CommandLine.arguments.count == 2 else {
    fail("Usage: swift ocr_page.swift /path/to/one-page.png", code: 64)
}

let inputURL = URL(fileURLWithPath: CommandLine.arguments[1])
guard let imageSource = CGImageSourceCreateWithURL(inputURL as CFURL, nil),
      CGImageSourceGetType(imageSource) as String? == "public.png",
      CGImageSourceGetCount(imageSource) == 1,
      let image = CGImageSourceCreateImageAtIndex(imageSource, 0, nil) else {
    fail("Input must be a readable, single-image PNG file.", code: 65)
}

let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.recognitionLanguages = ["en-US"]
request.usesLanguageCorrection = false

do {
    // CGImage input is explicitly upright; render PDF pages upright beforehand.
    let handler = VNImageRequestHandler(cgImage: image, orientation: .up, options: [:])
    try handler.perform([request])
    let observations = (request.results ?? []).enumerated().compactMap { index, observation -> RecognizedRegion? in
        guard let candidate = observation.topCandidates(1).first else { return nil }
        let box = observation.boundingBox
        return RecognizedRegion(
            index: index,
            text: candidate.string,
            confidence: candidate.confidence,
            boundingBox: NormalizedBox(
                x: Double(box.origin.x), y: Double(box.origin.y),
                width: Double(box.width), height: Double(box.height)
            )
        )
    }
    let result = PageRecognition(
        requestRevision: request.revision,
        imageWidth: image.width,
        imageHeight: image.height,
        observations: observations
    )
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]
    FileHandle.standardOutput.write(try encoder.encode(result))
    FileHandle.standardOutput.write(Data("\n".utf8))
} catch {
    fail("Vision OCR failed: \(error.localizedDescription)", code: 70)
}
