within;
block Oba_FinalControl
  final parameter Real pressureError(unit="Pa", min=0, max=1000) = 25;
  final parameter Real smoothingSeconds(unit="s", min=0, max=86400) = 300;
end Oba_FinalControl;
