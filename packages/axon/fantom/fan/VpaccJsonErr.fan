// Private transport failure. Public mapping is the existing invalid_configuration root envelope.
const class VpaccJsonErr : Err
{
  const Str phase
  const Int offset
  new make(Str phase, Int offset, Str message) : super(message)
  {
    this.phase = phase
    this.offset = offset
  }
}
