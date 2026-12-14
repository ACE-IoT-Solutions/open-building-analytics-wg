// Original OBA archive binding, MIT. No rule or stage arithmetic.
using util

** The pod contains a byte-exact Xeto archive plus its binding manifest and notices.
const class ObaPackage
{
  ** Read immutable generated binding metadata from this pod.
  static Str:Obj? manifest()
  {
    input := ObaPackage#.pod.file(`/res/bindings.json`).in
    try
      return ((Str:Obj?)JsonInStream(input).readJson).toImmutable
    finally
      input.close
  }

  ** Install the bundled Xeto library into an explicitly selected Fantom environment.
  ** Existing different bytes are refused; no other library is changed.
  static File install(File home)
  {
    home = home.normalize
    if (!Env.cur.path.any |p| { p.normalize == home })
      throw ArgErr("Installation target must already be on the active Fantom environment path")
    archive := ObaPackage#.pod.file(`/res/aceiot.oba.xetolib`).readAllBuf
    expected := manifest["librarySha256"] as Str ?: throw Err("Missing archive fingerprint")
    if (archive.toDigest("SHA-256").toHex != expected) throw Err("Bundled Xeto archive fingerprint mismatch")
    target := home + `lib/xeto/aceiot.oba.xetolib`
    if (target.exists)
    {
      if (target.readAllBuf.toDigest("SHA-256").toHex != expected)
        throw Err("Refusing to replace a different installed aceiot.oba library")
      return target
    }
    target.parent.create
    output := target.out
    try output.writeBuf(archive.seek(0))
    finally output.close
    return target
  }
}
