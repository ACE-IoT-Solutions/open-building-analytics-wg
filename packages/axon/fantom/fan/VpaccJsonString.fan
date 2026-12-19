// Native UTF-16 storage, with explicit scalar-value validation after JSON escape decoding.
class VpaccJsonString
{
  internal static VpaccStringRead read(Str text, Int start, Str phase)
  {
    if (start >= text.size || text[start] != '"') throw bad(phase, start)
    out := StrBuf()
    i := start + 1
    closed := false
    while (i < text.size)
    {
      c := text[i++]
      if (c == '"') { closed = true; break }
      if (c < 32) throw bad(phase, i-1)
      if (c != '\\') { out.addChar(c); continue }
      if (i == text.size) throw bad(phase, i)
      escape := text[i++]
      switch (escape)
      {
        case '"': out.addChar('"')
        case '\\': out.addChar('\\')
        case '/': out.addChar('/')
        case 'b': out.addChar(8)
        case 'f': out.addChar(12)
        case 'n': out.addChar(10)
        case 'r': out.addChar(13)
        case 't': out.addChar(9)
        case 'u':
          code := 0
          for (j := 0; j < 4; ++j)
          {
            if (i == text.size) throw bad(phase, i)
            digit := hex(text[i++])
            if (digit < 0) throw bad(phase, i-1)
            code = code*16 + digit
          }
          out.addChar(code)
        default: throw bad(phase, i-1)
      }
    }
    if (!closed) throw bad(phase, i)
    value := out.toStr
    for (j := 0; j < value.size; ++j)
    {
      c := value[j]
      if (c >= 0xd800 && c <= 0xdbff)
      {
        if (++j == value.size || value[j] < 0xdc00 || value[j] > 0xdfff)
          throw VpaccJsonErr(phase, start, "Unpaired Unicode surrogate")
      }
      else if (c >= 0xdc00 && c <= 0xdfff)
        throw VpaccJsonErr(phase, start, "Unpaired Unicode surrogate")
    }
    return VpaccStringRead(value, i)
  }

  private static Int hex(Int c)
  {
    if (c >= '0' && c <= '9') return c-'0'
    if (c >= 'a' && c <= 'f') return c-'a'+10
    if (c >= 'A' && c <= 'F') return c-'A'+10
    return -1
  }
  private static VpaccJsonErr bad(Str p, Int i) { VpaccJsonErr(p, i, "Invalid JSON string") }
}

internal const class VpaccStringRead
{
  const Str value
  const Int end
  new make(Str value, Int end) { this.value = value; this.end = end }
}
