// Original OBA pod CLI transport, MIT. No rule or stage arithmetic.
using util
using xeto
using haystack

class Main
{
  Int main(Str[] args)
  {
    session := ObaSession()
    if (args.isEmpty || args == ["--describe"])
    {
      JsonOutStream(Env.cur.out).writeJson(["rules": session.rules, "library": ObaPackage.manifest]).flush
      return 0
    }
    if (args.size != 2 || args[0] != "--batch") throw ArgErr("Usage: fan aceiotOba [--describe | --batch jobs.json]")
    jobs := (Obj?[])JsonInStream(File.os(args[1]).in).readJson
    results := Obj?[,]
    jobs.each |item|
    {
      job := (Str:Obj?)item
      history := ZincReader(((Str)job["historyZinc"]).in).readGrid
      overrides := ZincReader(((Str)job["overridesZinc"]).in).readVal as Dict ?: throw ArgErr("Overrides must be a Zinc dictionary")
      output := session.run((Str)job["ruleId"], history, overrides)
      rows := Obj?[,]
      output.each |row| { rows.add(plain(row)) }
      results.add(["id": job["id"], "rows": rows, "summary": plain(output.meta["summary"]), "timeline": plain(output.meta["timeline"])])
    }
    Env.cur.out.printLine("OBA_POD_BEGIN")
    JsonOutStream(Env.cur.out).writeJson(results).flush
    Env.cur.out.printLine("\nOBA_POD_END")
    return 0
  }

  private static Obj? plain(Obj? value)
  {
    if (value is Number)
    {
      number := ((Number)value).toFloat
      if (number.isNaN || number == Float.posInf || number == Float.negInf) throw Err("Unexpected nonfinite native output")
      return number
    }
    if (value is DateTime) return ((DateTime)value).toIso
    if (value is Dict)
    {
      result := Str:Obj?[:]
      ((Dict)value).each |v, k| { result[k] = plain(v) }
      return result
    }
    if (value is List) return ((Obj?[])value).map |v->Obj?| { plain(v) }
    return value
  }
}
