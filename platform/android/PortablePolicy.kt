// JVM/Kotlin reference; not an Android application or a browser interceptor.
object GuardianPolicy {
    private val modalities = setOf("text","image","video","speech","acoustic","url","ocr","visual","audio")
    private val decisions = setOf("allow","block","review","unknown","restrict")
    fun decide(required: List<String>, evidence: Map<String,String>): String {
        if (required.any { it !in modalities } || evidence.any { it.key !in modalities || it.value !in decisions }) return "unknown"
        for (decision in listOf("block","review","restrict")) if (decision in evidence.values) return decision
        return if (required.isNotEmpty() && required.all { evidence[it]=="allow" }) "allow" else "unknown"
    }
    fun regions(width: Int,height: Int): List<List<Int>>? {
        if (width !in 1..32768 || height !in 1..32768) return null
        val short=minOf(width,height);val long=maxOf(width,height)
        if(short<96||long<2*short)return emptyList()
        val extent=maxOf(short,(long+1)/2)
        return listOf(0,(long-extent)/2,long-extent).distinct().sorted().map { if(width>height) listOf(it,0,extent,height) else listOf(0,it,width,extent) }
    }
}
