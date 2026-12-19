// Strict UTF-8 input owner; the bundled generic decoder accepts overlong encodings.
class VpaccUtf8
{
  static Str decode(Buf raw)
  {
    out := StrBuf()
    i := 0
    while (i < raw.size)
    {
      start := i
      lead := raw[i++]
      cp := lead
      count := 0
      minimum := 0
      if (lead <= 0x7f) {}
      else if (lead >= 0xc2 && lead <= 0xdf)
      {
        cp = lead.and(0x1f); count = 1; minimum = 0x80
      }
      else if (lead >= 0xe0 && lead <= 0xef)
      {
        cp = lead.and(0x0f); count = 2; minimum = 0x800
      }
      else if (lead >= 0xf0 && lead <= 0xf4)
      {
        cp = lead.and(0x07); count = 3; minimum = 0x10000
      }
      else throw bad(start)
      for (j := 0; j < count; ++j)
      {
        if (i == raw.size) throw bad(start)
        next := raw[i++]
        if (next < 0x80 || next > 0xbf) throw bad(start)
        cp = cp.shiftl(6).or(next.and(0x3f))
      }
      if (cp < minimum || cp > 0x10ffff || (cp >= 0xd800 && cp <= 0xdfff))
        throw bad(start)
      out.addChar(cp)
    }
    return out.toStr
  }

  private static VpaccJsonErr bad(Int i) { VpaccJsonErr("utf8", i, "Invalid UTF-8") }
}
