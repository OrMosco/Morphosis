import sys, importlib

project_path = r"C:\Users\Or\Documents\dalus\src"  # הנתיב שלך כמו בצילום

if project_path not in sys.path:
    sys.path.append(project_path)

importlib.invalidate_caches()

import main
importlib.reload(main)

a = main.run()
