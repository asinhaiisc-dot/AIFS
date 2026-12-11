#!/usr/bin/env python3
"""Run a command, report wall time (monotonic), user/sys CPU and max RSS of the child. usage: timeit.py cmd args..."""
import sys, time, subprocess, resource
t0 = time.monotonic()
rc = subprocess.call(sys.argv[1:], stdout=open("out.txt", "w"), stderr=open("err.txt", "w"))
t1 = time.monotonic()
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
print(f"rc={rc} wall_s={t1-t0:.3f} user_s={ru.ru_utime:.2f} sys_s={ru.ru_stime:.2f} maxrss_kB={ru.ru_maxrss}")
