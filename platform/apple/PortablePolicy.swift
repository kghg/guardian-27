// Pure shared policy reference; does not acquire or render content.
import Foundation
public enum GuardianPolicy {
    static let modalities: Set<String> = ["text","image","video","speech","acoustic","url","ocr","visual","audio"]
    static let decisions: Set<String> = ["allow","block","review","unknown","restrict"]
    public static func decide(required: [String], evidence: [String:String]) -> String {
        guard required.allSatisfy({modalities.contains($0)}), evidence.allSatisfy({modalities.contains($0.key) && decisions.contains($0.value)}) else { return "unknown" }
        for decision in ["block","review","restrict"] { if evidence.values.contains(decision) { return decision } }
        return !required.isEmpty && required.allSatisfy({ evidence[$0] == "allow" }) ? "allow" : "unknown"
    }
    public static func regions(width: Int, height: Int) -> [[Int]]? {
        guard (1...32768).contains(width), (1...32768).contains(height) else { return nil }
        let short = min(width,height), long = max(width,height)
        guard short >= 96, long >= 2*short else { return [] }
        let extent = max(short,(long+1)/2)
        return Set([0,(long-extent)/2,long-extent]).sorted().map { width > height ? [$0,0,extent,height] : [0,$0,width,extent] }
    }
}
