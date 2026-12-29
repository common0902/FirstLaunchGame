import sys, runpy; sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0] or ".")
for f in sys.argv[1:]: runpy.run_path(f, run_name="__main__")
