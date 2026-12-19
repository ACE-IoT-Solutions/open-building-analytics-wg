// Lossless token leaf only. This class is not a full JSON loader or scientific Number.
const class VpaccRawNumber
{
  const Str token
  const Bool floating

  private new make(Str token, Bool floating)
  {
    this.token = token
    this.floating = floating
  }

  // Receive one complete JSON number lexeme; never call Int/Float.fromStr here.
  static VpaccRawNumber parse(Str text)
  {
    i := 0
    n := text.size
    if (i < n && text[i] == '-') ++i
    if (i == n) throw bad
    if (text[i] == '0') ++i
    else
    {
      if (text[i] < '1' || text[i] > '9') throw bad
      while (i < n && digit(text[i])) ++i
    }
    floating := false
    if (i < n && text[i] == '.')
    {
      floating = true
      ++i
      start := i
      while (i < n && digit(text[i])) ++i
      if (i == start) throw bad
    }
    if (i < n && (text[i] == 'e' || text[i] == 'E'))
    {
      floating = true
      ++i
      if (i < n && (text[i] == '+' || text[i] == '-')) ++i
      start := i
      while (i < n && digit(text[i])) ++i
      if (i == start) throw bad
    }
    if (i != n) throw bad
    return make(text, floating)
  }

  private static Bool digit(Int c) { c >= '0' && c <= '9' }
  private static ArgErr bad() { ArgErr("Expected a complete JSON number token") }
}
