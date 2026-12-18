import sys
from pathlib import Path
root=Path(__file__).parent/'context'
sys.path.insert(0,str(root))
from conformance.profile_runner import main
raise SystemExit(main())
