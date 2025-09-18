import importlib, sys
try:
    m = importlib.import_module('src.ui')
    print('OK', dir(m))
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
