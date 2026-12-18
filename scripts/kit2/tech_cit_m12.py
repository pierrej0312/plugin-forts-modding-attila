import sys, runpy
sys.argv = [sys.argv[0], "m12"] + sys.argv[1:]
runpy.run_path("/root/w/geo/kit2/tech_cit_bloc.py", run_name="__main__")
