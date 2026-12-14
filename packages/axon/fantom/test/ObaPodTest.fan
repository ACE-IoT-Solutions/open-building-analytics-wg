// Original independently specified boundary checks for the typed pod binding, MIT.
using xeto
using haystack

class ObaPodTest : Test
{
  Void testTypedBoundaryAndCanonicalBinding()
  {
    session := ObaSession()
    verifyEq(session.rules.size, 16)
    good := history("100Pa", "1", "0sec")
    params := ZincReader("{smoothingSeconds:0sec confirmationSeconds:0sec}".in).readVal as Dict
    result := session.run("g36.mzvav.fc01", good, params)
    verifyEq(result.meta["summary"]->status, "fault")
    verifyEq(((Number)((Dict)result.meta["summary"])["faultSeconds"]).toFloat, 60f)
    verifyEq(result.size, 2)
    unknown := session.run("g36.mzvav.fc01", history("100Pa", "T", "0sec"), params)
    verifyEq(unknown.first["raw"], null)
    historical := session.run("g36.mzvav.fc01", history("100Pa", "1", "-3600sec"), params)
    verifyEq(historical.first["raw"], true)
    verifyFailure(|->| { session.run("unknown.rule", good) } )
    verifyFailure(|->| { session.run("g36.mzvav.fc01", history("100kPa", "1", "0sec"), params) } )
    verifyFailure(|->| { session.run("g36.mzvav.fc01", good, ZincReader("{smoothingSeconds:T}".in).readVal) } )
    verifyFailure(|->| { session.run("g36.mzvav.fc01", good, ZincReader("{testModeDurationSeconds:7201sec}".in).readVal) } )
    verifyFailure(|->| { session.run("g36.mzvav.fc01", good, ZincReader("{roleUnits:{}}".in).readVal) } )
    verifyFailure(|->| { session.run("g36.mzvav.fc01", good, ZincReader("{testModeDurationSeconds:INFsec}".in).readVal) } )
  }

  Void testDifferentArchiveIsNeverOverwritten()
  {
    target := ObaPackage.install(Env.cur.workDir)
    bytes := target.readAllBuf
    try
    {
      target.out.print("different archive").close
      verifyFailure(|->| { ObaPackage.install(Env.cur.workDir) } )
      verifyEq(target.readAllStr, "different archive")
    }
    finally
    {
      restore(target, bytes)
    }
  }

  private Void restore(File target, Buf bytes)
  {
    output := target.out
    try output.writeBuf(bytes)
    finally output.close
  }

  private Grid history(Str pressure, Str proof, Str changed)
  {
    ZincReader("ver:\"3.0\"\nts,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command,supply_fan_operating_status,zone_group_mode_last_changed_at\n2026-01-01T00:00:00Z,$pressure,250Pa,100%,$proof,$changed\n2026-01-01T00:01:00Z,$pressure,250Pa,100%,$proof,$changed\n".in).readGrid
  }

  private Void verifyFailure(|->| action)
  {
    failed := false
    try action()
    catch (Err error) { failed = true }
    verify(failed, "Expected typed binding rejection")
  }
}
