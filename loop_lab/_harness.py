"""Tiny test runner copied next to the candidate solution. Stdlib only.

Prints one JSON line: {"passed": int, "total": int, "failures": [{"test", "message"}]}.
"""
import importlib.util
import json
import sys
import traceback


def eq(actual, expected, label=""):
    if actual != expected:
        prefix = f"{label}: " if label else ""
        raise AssertionError(f"{prefix}expected {expected!r}, got {actual!r}")


def raises(exc_type, fn, *args, label=""):
    try:
        fn(*args)
    except exc_type:
        return
    except Exception as e:  # wrong exception type
        raise AssertionError(f"{label}: expected {exc_type.__name__}, got {type(e).__name__}: {e}")
    raise AssertionError(f"{label}: expected {exc_type.__name__}, nothing raised")


def main(test_path):
    spec = importlib.util.spec_from_file_location("tests_under_run", test_path)
    mod = importlib.util.module_from_spec(spec)
    failures, names = [], []
    try:
        spec.loader.exec_module(mod)
        names = sorted(n for n in dir(mod) if n.startswith("test_") and callable(getattr(mod, n)))
    except Exception as e:  # usually: the solution does not import
        print(json.dumps({"passed": 0, "total": 0,
                          "failures": [{"test": "<import>", "message": f"{type(e).__name__}: {e}"}]}))
        return
    for name in names:
        try:
            getattr(mod, name)()
        except AssertionError as e:
            failures.append({"test": name, "message": str(e) or "assertion failed"})
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)[-1]
            failures.append({"test": name, "message": f"{type(e).__name__}: {e} (line {tb.lineno})"})
    print(json.dumps({"passed": len(names) - len(failures), "total": len(names), "failures": failures}))


if __name__ == "__main__":
    main(sys.argv[1])
