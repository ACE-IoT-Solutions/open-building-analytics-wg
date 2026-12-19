"""Independent real profile-hook controls using synthetic functions, no SDK imports."""
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).parent
spec=importlib.util.spec_from_file_location("frozen_observer",HERE/"observer_core.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def function(namespace,code,name):
    exec(compile(code,"<synthetic-observer-route>","exec"),namespace)
    return namespace[name]


def run_case(label,prior):
    output=HERE/label
    output.mkdir()
    observer=module.Observer(output,[{"ruleId":"synthetic.rule","caseId":"synthetic.case"}])
    events=[]
    native=function({"__name__":"open_building_analytics.chilled_water"},
                    "def evaluate_exact():\n    return {'raw':[False]}\n","evaluate_exact")
    comparator=function({"__name__":"conformance.chilled_water","events":events},
        "def compare(actual, expected):\n    events.append('comparator-body')\n    return []\n","compare")
    runner=function({"__name__":"conformance.chilled_water","evaluate_exact":native,
                     "compare":comparator,"prior":prior,"events":events},
        "def run(rule_id,case):\n    actual=evaluate_exact()\n    errors=list(prior)\n    errors+=compare(actual,case['expected'])\n    events.append('later-work')\n    return errors\n","run")
    caught=None
    try:
        sys.setprofile(observer.profile)
        runner("synthetic.rule",{"id":"synthetic.case","expected":{"raw":[False]}})
    except BaseException as error:
        caught=type(error).__name__
    finally:
        sys.setprofile(None)
        observer.close()
    result={"label":label,"priorErrors":prior,"events":events,"exception":caught,
            "captured":observer.count}
    (output/"observed.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

valid=run_case("valid-return-before-comparator",[])
assert valid['events']==['comparator-body','later-work'] and valid['captured']==1
bad=run_case("schema-failure-before-comparator",['synthetic schema failure'])
assert bad['exception']=='FirstMismatch'
assert bad['events']==[], 'Comparator body executed after known runner schema failure: '+repr(bad)
(HERE/"complete.json").write_text(json.dumps({"syntheticOnly":True,"controls":2})+"\n")
