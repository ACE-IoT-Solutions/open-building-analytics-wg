"""Independent saved-envelope comparator; no source/candidate mathematics.

Only the original predeclared hand rational-hour fields receive 1e-12h.
Every key, array, Boolean, null and other number is exact (including -0).
"""
import math
import struct

HOURS = {'fault_hours','covered_hours','silence_hours'}

def compare(actual, expected, path=''):
    if type(expected) is bool or type(actual) is bool:
        return [] if type(actual) is type(expected) and actual == expected else [path+': Boolean differs']
    if isinstance(expected,(int,float)) and isinstance(actual,(int,float)):
        if not math.isfinite(actual) or not math.isfinite(expected):return [path+': nonfinite JSON number']
        key=path.rsplit('/',1)[-1]
        if key in HOURS and abs(float(actual)-float(expected)) <= 1e-12:
            # A tolerance may not conceal a signed-zero difference.
            if actual==0 and expected==0 and struct.pack('>d',float(actual)) != struct.pack('>d',float(expected)):
                return [path+': signed zero differs']
            return []
        return [] if struct.pack('>d',float(actual)) == struct.pack('>d',float(expected)) else [path+': number differs']
    if type(actual) is not type(expected):return [path+': kind differs']
    if isinstance(expected,dict):
        if actual.keys()!=expected.keys():return [path+': object keys differ']
        errors=[]
        for key,value in expected.items():
            escaped=key.replace('~','~0').replace('/','~1')
            errors.extend(compare(actual[key],value,path+'/'+escaped))
        return errors
    if isinstance(expected,list):
        if len(actual)!=len(expected):return [path+': array length differs']
        return [e for i,(a,b) in enumerate(zip(actual,expected)) for e in compare(a,b,path+'/'+str(i))]
    return [] if actual==expected else [path+': value differs']
