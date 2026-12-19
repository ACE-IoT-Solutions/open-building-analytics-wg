// Only the owned parser creates this immutable raw tree; actual native classes remain observable.
const class VpaccRawDocument
{
  const Obj? raw
  internal new make(Obj? tree) { raw = tree?.toImmutable }
}
