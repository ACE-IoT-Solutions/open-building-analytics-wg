"""Read-only full files/modes/symlinks inventory; safe before Root GO."""

import hashlib
import os
import stat
import sys
import traceback
from pathlib import Path


def inventory(roots, errors=None):
    rows = {}
    for root in roots:
        root = Path(root)
        paths = [root]

        def walk_error(error):
            if errors is None:
                raise error
            errors.append(dict(path=error.filename, error=repr(error)))

        if root.is_dir():
            for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
                paths.extend(Path(directory) / n for n in dirs + files)
        for path in paths:
            key = str(path)
            try:
                st = path.lstat()
                row = dict(mode=stat.S_IMODE(st.st_mode), kind=stat.S_IFMT(st.st_mode))
                if path.is_symlink():
                    row.update(target=os.readlink(path), resolved=str(path.resolve()))
                    if path.is_file():
                        row["targetSHA256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                elif path.is_file():
                    row.update(
                        bytes=st.st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest()
                    )
                rows[key] = row
            except BaseException:
                if errors is None:
                    raise
                errors.append(dict(path=str(path), traceback=traceback.format_exc()))
    return rows


def origins():
    return {
        name: dict(
            file=getattr(module, "__file__", None),
            packagePaths=list(getattr(module, "__path__", ())),
        )
        for name, module in sorted(sys.modules.items())
        if module is not None
    }


def options():
    result = {}
    pd = sys.modules.get("pandas")
    np = sys.modules.get("numpy")
    if pd is not None:
        from pandas._config.config import _registered_options

        result["pandas"] = {k: repr(pd.get_option(k)) for k in sorted(_registered_options)}
    if np is not None:
        result.update(
            numpyErrors=np.geterr(),
            numpyPrint={k: repr(v) for k, v in np.get_printoptions().items()},
        )
    return result
