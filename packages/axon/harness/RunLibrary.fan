// Original OBA runtime binding, MIT. No predicates or stage arithmetic live here.
using axonsh
using haystack
using hx
using hxm
using xeto

class RunLibrary
{
  Int main(Str[] args)
  {
    boot := ShellBoot()
    boot.bootLibs = boot.bootLibs.dup.add("hx.math")
    if (args.size < 2 || args[1] != "source")
      boot.bootLibs = boot.bootLibs.dup.add("aceiot.oba")
    sys := boot.init
    user := HxUser(Etc.dict4("id", Ref("obaSpike"), "username", "obaSpike",
                            "userRole", "su", "mod", DateTime.nowUtc))
    cx := ShellContext(sys, user, Env.cur.out)
    return cx.run(File.os(args.first).readAllStr)
  }
}
