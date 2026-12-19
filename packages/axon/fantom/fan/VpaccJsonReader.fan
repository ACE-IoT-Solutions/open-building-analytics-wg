// Complete portable VPACC lexical JSON owner; no numerical conversion or Hayson normalization.
class VpaccJsonReader
{
  private Str text
  private Int index := 0
  private new make(Str text) { this.text = text }

  static VpaccRawDocument read(Str text)
  {
    precheck(text)
    reader := VpaccJsonReader(text)
    reader.white
    root := reader.value
    reader.white
    if (reader.index != text.size) throw reader.bad
    return VpaccRawDocument(root)
  }

  static VpaccRawDocument readBytes(Buf raw) { read(VpaccUtf8.decode(raw)) }

  // This prepass intentionally visits strings even when a duplicate overwrites their values.
  private static Void precheck(Str text)
  {
    depth := 0
    i := 0
    while (i < text.size)
    {
      c := text[i]
      if (c == '"')
      {
        decoded := VpaccJsonString.read(text, i, "lexical-string")
        i = decoded.end
        continue
      }
      if (c == '[' || c == '{')
      {
        ++depth
        // This is the existing portable VPACC policy, not a new generic JSON limit.
        if (depth > 127)
          throw VpaccJsonErr("lexical-depth", i, "VPACC JSON container depth exceeds 127")
      }
      else if (c == ']' || c == '}') --depth
      ++i
    }
  }

  private Obj? value()
  {
    if (index == text.size) throw bad
    switch (text[index])
    {
      case '"':
        decoded := VpaccJsonString.read(text, index, "json-syntax")
        index = decoded.end
        return decoded.value
      case '{': return object
      case '[': return array
      case 't': literal("true"); return true
      case 'f': literal("false"); return false
      case 'n': literal("null"); return null
      default: return number
    }
  }

  private Str:Obj? object()
  {
    ++index
    result := Str:Obj?[:] { ordered = true }
    white
    if (take('}')) return result
    while (true)
    {
      if (index == text.size || text[index] != '"') throw bad
      key := VpaccJsonString.read(text, index, "json-syntax")
      index = key.end
      white
      if (!take(':')) throw bad
      white
      // Map replacement retains the first key position, including when the final value is null.
      result[key.value] = value
      white
      if (take('}')) return result
      if (!take(',')) throw bad
      white
    }
    throw bad
  }

  private Obj?[] array()
  {
    ++index
    result := Obj?[,]
    white
    if (take(']')) return result
    while (true)
    {
      result.add(value)
      white
      if (take(']')) return result
      if (!take(',')) throw bad
      white
    }
    throw bad
  }

  private VpaccRawNumber number()
  {
    start := index
    if (take('-')) {}
    if (index == text.size) throw bad
    if (take('0')) {}
    else
    {
      if (text[index] < '1' || text[index] > '9') throw bad
      while (index < text.size && digit(text[index])) ++index
    }
    if (take('.'))
    {
      first := index
      while (index < text.size && digit(text[index])) ++index
      if (first == index) throw bad
    }
    if (take('e') || take('E'))
    {
      if (!take('+')) take('-')
      first := index
      while (index < text.size && digit(text[index])) ++index
      if (first == index) throw bad
    }
    return VpaccRawNumber.parse(text[start..<index])
  }

  private Void literal(Str word)
  {
    word.each |c|
    {
      if (!take(c)) throw bad
    }
  }
  private Bool take(Int c)
  {
    if (index == text.size || text[index] != c) return false
    ++index
    return true
  }
  private Void white()
  {
    while (index < text.size && [9,10,13,32].contains(text[index])) ++index
  }
  private static Bool digit(Int c) { c >= '0' && c <= '9' }
  private VpaccJsonErr bad() { VpaccJsonErr("json-syntax", index, "Invalid JSON document") }
}
