"""Deferred two-entry independent weather-helper acquisition, no zone/candidate calls."""
import argparse
import json
import math
import struct
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import opaque, save
from runtime import exception, postflight, preflight


def bits(value):
    return struct.pack('>d', float(value)).hex()


def scalar(value):
    value = float(value)
    return {'bits': bits(value), 'class': 'NaN' if math.isnan(value) else (
        'finite' if math.isfinite(value) else 'positiveInfinity' if value > 0 else 'negativeInfinity')}


def series(value):
    return {'class': type(value).__module__ + '.' + type(value).__name__, 'dtype': str(value.dtype),
            'name': value.name, 'indexClass': type(value.index).__module__ + '.' + type(value.index).__name__,
            'indexName': value.index.name, 'index': value.index.tolist(),
            'values': [scalar(x) for x in value.tolist()]}


def warning_rows(rows):
    return [{'class': r.category.__module__ + '.' + r.category.__name__, 'message': str(r.message),
             'filename': r.filename, 'lineno': r.lineno} for r in rows]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    packet, out = args.packet, args.out
    reference = json.loads((packet / 'RUNTIME.json').read_bytes())
    inputs = json.loads((packet / 'INPUTS.json').read_bytes())
    initialized = {}
    try:
        np, pd, helper, guard, before = preflight(packet, reference, out, initialized)
        index = pd.RangeIndex(0, 20, name='oracle_row')
        temperature = pd.Series([struct.unpack('>d', bytes.fromhex(c['canonicalTemperature']['float64Bits']))[0]
                                 for c in inputs['cases']], index=index, name='dry_bulb_c', dtype='float64')
        ratio = pd.Series([struct.unpack('>d', bytes.fromhex(c['canonicalRH']['float64Bits']))[0]
                           for c in inputs['cases']], index=index, name='rh_ratio', dtype='float64')
        opaque(out / 'canonical-inputs.pkl', (temperature, ratio))
        save(out / 'canonical-inputs.json', {'temperature': series(temperature), 'ratio': series(ratio)})
        for position, case in enumerate(inputs['cases']):
            if bits(temperature.iloc[position]) != case['canonicalTemperature']['float64Bits']:
                raise RuntimeError('Temperature construction bits differ')
            if bits(ratio.iloc[position]) != case['canonicalRH']['float64Bits']:
                raise RuntimeError('Ratio construction bits differ')
        with warnings.catch_warnings(record=True) as captured:
            percent = (ratio * np.float64(100.0)).rename('rh_pct')
        opaque(out / 'formula-operands.pkl', (temperature, ratio, percent, captured))
        save(out / 'formula-operands.json', {'percent': series(percent), 'warnings': warning_rows(captured)})
        for position, case in enumerate(inputs['cases']):
            wanted = case['oracleFormulaRHOperand']['expectedBits']
            actual = scalar(percent.iloc[position])
            if (wanted is not None and actual['bits'] != wanted) or (
                wanted is None and actual['class'] != 'NaN'
            ):
                raise RuntimeError('Independent conversion operand witness differs: ' + case['id'])
        if list(inputs['helperMethods']) != ['dewpoint_c_from_db_rh', 'wetbulb_c_stull']:
            raise RuntimeError('Unreviewed helper entry membership')
        completed = []
        for name in inputs['helperMethods']:
            entry = out / name
            entry.mkdir()
            opaque(entry / 'arguments.pkl', (temperature, percent))
            save(entry / 'arguments.json', {'temperature': series(temperature), 'rhPercent': series(percent)})
            value = error = None
            with warnings.catch_warnings(record=True) as captured:
                try:
                    value = getattr(helper, name)(temperature, percent)
                except BaseException as actual_error:
                    error = actual_error
            # No string/typed projection or assertions precede opaque persistence.
            opaque(entry / 'returned.pkl', {'return': value, 'exception': error, 'warnings': captured})
            save(entry / 'warnings.json', warning_rows(captured))
            if error is not None:
                save(entry / 'exception.json', exception(error))
                raise RuntimeError('First actual helper exception, retained without retry') from error
            actual = series(value)
            save(entry / 'returned.json', actual)
            if not isinstance(value, pd.Series) or str(value.dtype) != 'float64' or not value.index.equals(index):
                raise RuntimeError('Unexpected returned shape/type/index')
            if len(actual['values']) != 20:
                raise RuntimeError('Unexpected returned membership')
            completed.append(name)
            save(entry / 'complete.json', {'helper': name, 'observations': 20, 'oracleOnly': True})
        save(out / 'worker-complete.json', {'helpers': completed, 'formulaObservations': 40,
                                          'zoneEvaluations': 0})
    except BaseException as error:
        opaque(out / 'worker-failure.pkl', error)
        save(out / 'worker-failure.json', exception(error))
        raise
    finally:
        if initialized:
            try:
                postflight(initialized['np'], initialized['pd'], initialized['guard'],
                           initialized['before'], out)
            except BaseException as post_error:
                save(out / 'worker-postflight-failure.json', {
                    'phase': 'postflight', 'originalFailureRetainedSeparately': True,
                    'exception': exception(post_error)})
                raise
        else:
            save(out / 'worker-postflight-uninitialized.json', {
                'phase': 'postflight', 'reason': 'numpy/pandas state never fully initialized',
                'newImportsAttempted': False})


if __name__ == '__main__':
    main()
