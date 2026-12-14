// Original OBA benchmark transport. No rule/window/confirmation arithmetic lives here.
using axonsh
using haystack
using hx
using hxm
using util
using xeto

class StageBenchmark
{
  Int main(Str[] args)
  {
    boot := ShellBoot()
    boot.bootLibs = boot.bootLibs.dup.add("hx.math").add("aceiot.oba")
    sys := boot.init
    user := HxUser(Etc.dict4("id", Ref("obaAx3"), "username", "obaAx3",
                            "userRole", "su", "mod", DateTime.nowUtc))
    cx := ShellContext(sys, user, Env.cur.out)
    stage := cx.evalToFunc(File.os(args[0]).readAllStr)
    count := args[1].toInt
    width := args[2].toInt
    legacy := args[3] == "true"
    started := Duration.now
    result := (Dict)stage.call(cx, [Number.makeInt(count), Number.makeInt(width), legacy])
    elapsed := Duration.now - started
    report := Str:Obj?[
      "intervals": count, "samples": count + 1,
      "periodSeconds": 60, "widthSeconds": width,
      "legacy": legacy, "elapsedMs": elapsed.ticks.toFloat / 1_000_000f,
    ]
    result.each |v, k| { report[k] = v is Number ? ((Number)v).toFloat : v }
    Env.cur.out.printLine("OBA_AX3_BEGIN")
    JsonOutStream(Env.cur.out).writeJson(report).flush
    Env.cur.out.printLine("\nOBA_AX3_END")
    return 0
  }
}
