// Original OBA typed Fantom-to-Axon binding, MIT. Predicates and stages stay Axon.
using axonsh
using haystack
using hx
using hxm
using xeto

** A single-threaded, local Haxall session bound to this pod's exact compiled Axon.
class ObaSession
{
  ** Install the bundled library before booting a fresh shell context.
  new make(File home := Env.cur.workDir, OutStream out := Env.cur.out)
  {
    metadata = ObaPackage.manifest
    expectedRuntime := metadata["runtimeVersion"] as Str
    if (Pod.find("axonsh").version.toStr != expectedRuntime)
      throw Err("Unsupported Haxall runtime version")
    ObaPackage.install(home)
    boot := ShellBoot()
    boot.bootLibs = boot.bootLibs.dup.add("hx.math").add("aceiot.oba")
    sys := boot.init
    user := HxUser(Etc.dict4("id", Ref("obaPod"), "username", "obaPod",
                            "userRole", "su", "mod", DateTime.nowUtc))
    context = ShellContext(sys, user, out)
    verifyLoadedBodies
  }

  ** List the rule IDs bound by this exact bundled library.
  Str[] rules() { ((Str:Obj?)metadata["rules"]).keys.dup.sort }

  ** Run one canonical rule on a unit-carrying history grid and numeric overrides.
  ** Native Axon wrappers enforce their trusted bindings, units, chronology and bounds.
  Grid run(Str ruleId, Grid history, Dict overrides := Etc.dict0)
  {
    rule := ((Str:Obj?)metadata["rules"])[ruleId] as Str
    if (rule == null) throw ArgErr("Unknown OBA rule: $ruleId")
    return (Grid)context.call("aceiot.oba::$rule", [history, overrides])
  }

  ** Verify every helper and rule body against the packaged archive, including cached namespaces.
  private Void verifyLoadedBodies()
  {
    expected := (Str:Obj?)metadata["functionBodySha256"]
    funcs := context.ns.lib("aceiot.oba").funcs
    if (funcs.names.dup.sort != expected.keys.dup.sort) throw Err("Loaded OBA function set differs from pod")
    expected.each |digest, name|
    {
      body := funcs.get(name).meta["axon"] as Str ?: throw Err("Missing Axon body: $name")
      if (body.toBuf.toDigest("SHA-256").toHex != digest)
        throw Err("Loaded OBA function differs from pod: $name")
    }
  }

  private Str:Obj? metadata
  private ShellContext context
}
