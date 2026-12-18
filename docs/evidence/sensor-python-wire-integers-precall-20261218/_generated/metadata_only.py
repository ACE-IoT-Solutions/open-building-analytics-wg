import sys,json,os
from pathlib import Path
record=dict(scope="Current metadata-only clean process; not captured historical124 policy",before=sys.get_int_max_str_digits(),intInfo={name:getattr(sys.int_info,name) for name in ["bits_per_digit","sizeof_digit","default_max_str_digits","str_digits_check_threshold"]},flags={name:getattr(sys.flags,name) for name in ["safe_path","no_site","dont_write_bytecode","hash_randomization","ignore_environment","int_max_str_digits"]},environment=dict(os.environ),version=sys.version,executable=sys.executable)
sys.path[:0]=[str(Path(sys.argv[1])/"source/packages/python/src"),str(Path(sys.argv[1])/"dependencies")]
import open_building_analytics.sensor_sweeps.engine
record["afterNativeImports"]=sys.get_int_max_str_digits()
record["sysPath"]=list(sys.path)
record["detectorCalls"]=0
print(json.dumps(record,indent=2))
