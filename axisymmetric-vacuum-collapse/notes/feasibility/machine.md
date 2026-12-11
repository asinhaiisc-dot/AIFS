# The machine, re-measured (2026-12-11, about 12:57-13:10 UTC)

Reading of "the resources we have at present": this Claude session's own cloud container. That reading is the
coordinator's assumption, not confirmed by the requester. Everything below was measured in this session; the
earlier note was not trusted. All commands were run from bash in the container.

## Summary

| item | earlier note | measured now | status |
|---|---|---|---|
| CPU | 4 vCPU Xeon | 4 vCPU, "Intel(R) Xeon(R) Processor @ 2.30GHz", family 6 model 173, 1 thread per core, KVM guest, AVX-512 present | confirmed |
| memory visible | - | MemTotal 16473332 kB (15.7 GiB), no swap | measured |
| memory usable by shell commands | 13.35 GiB (cgroup) | 14338387968 bytes = 13.354 GiB at `/sys/fs/cgroup/memory/process_api/<id>/claude-code-bash/memory.limit_in_bytes` | confirmed |
| CPU quota | - | none (`cpu.cfs_quota_us` = -1) | measured |
| disk | about 60 GiB | `/dev/vda` 252G, 8.8G used, **61G available** | confirmed |
| GPU | none | `nvidia-smi` not found, no `/dev/nvidia*` | confirmed (no GPU) |
| compilers | gcc 13 | gcc 13.3.0, g++ 13.3.0, clang 18.1.3, cmake 3.28.3, make 4.3; **no gfortran, no MPI** (both installable from apt) | confirmed, with additions |
| Python | 3.13, numpy only | Python 3.13.18, numpy 2.5.3; scipy, sympy, numba, matplotlib absent (PyPI reachable) | confirmed |
| PyPI | reachable | `pip download nrpy` succeeded (nrpy 2.2026.10) | confirmed |
| apt | reachable | `apt-get update` fetched 35.0 MB in 4 s; gfortran, libopenmpi-dev, libgsl-dev have candidates | confirmed |
| arXiv | - | PDFs from arxiv.org fine; the export.arxiv.org search API returned `503` and `Rate exceeded.` repeatedly | measured (partial failure) |
| `/usr/bin/time` | - | absent (wrote `scripts/timeit.py` instead) | measured |
| command caps | 10 min foreground, 2 h background | not re-measured (a property of the tool, stated in the tool description: foreground max 600000 ms, background max 7200000 ms). Additionally observed: a foreground `sleep 240` is refused by the tool. | taken from tool description |
| container reset between turns | possible | not testable from inside; uptime was 1 min when this work started, i.e. the container was fresh | not verified |
| system clock | - | local clock agrees with an external HTTP `Date:` header to the second | measured |

OS: Ubuntu 24.04.5 LTS, kernel 6.18.44, running as root.

## Commands and outputs

```
$ date -u; uptime; nproc
Fri Dec 11 12:57:23 UTC 2026
 12:57:23 up 1 min,  0 user,  load average: 0.00, 0.00, 0.00
4

$ lscpu   (excerpt)
Architecture:        x86_64
CPU(s):              4
Model name:          Intel(R) Xeon(R) Processor @ 2.30GHz
CPU family:          6
Model:               173
Thread(s) per core:  1
Core(s) per socket:  4
Socket(s):           1
BogoMIPS:            4600.00
Flags:               ... avx avx2 fma avx512f avx512dq avx512cd avx512bw avx512vl avx512_vnni avx512_fp16 amx_tile ...
Hypervisor vendor:   KVM
L1d cache:           192 KiB (4 instances)
L2 cache:            8 MiB (4 instances)
L3 cache:            504 MiB (1 instance)      <- as reported by the hypervisor; not to be trusted as dedicated cache
NUMA node(s):        1

$ free -h
               total        used        free      shared  buff/cache   available
Mem:            15Gi       380Mi        15Gi        15Mi       296Mi        15Gi
Swap:             0B          0B          0B
$ head -1 /proc/meminfo
MemTotal:       16473332 kB

$ cat /proc/self/cgroup
4:memory:/process_api/<id>/claude-code-bash
1:cpu:/      (cgroup v1; other controllers at /)
$ find /sys/fs/cgroup/memory -maxdepth 4 -name memory.limit_in_bytes | while read f; do echo "$f $(cat $f)"; done
/sys/fs/cgroup/memory/memory.limit_in_bytes 9223372036854771712
/sys/fs/cgroup/memory/sbx-telemetry/memory.limit_in_bytes 67108864
/sys/fs/cgroup/memory/process_api/<id>/claude-code-bash/memory.limit_in_bytes 14338387968
/sys/fs/cgroup/memory/process_api/<id>/memory.limit_in_bytes 9223372036854771712
/sys/fs/cgroup/memory/process_api/memory.limit_in_bytes 9223372036854771712
$ python3 -c "print(14338387968/2**30)"
13.35366439819336
$ cat /sys/fs/cgroup/cpu/cpu.cfs_quota_us
-1

$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda        252G  8.8G   61G  13% /

$ nvidia-smi
/bin/bash: line 1: nvidia-smi: command not found
$ ls /dev/nvidia*
ls: cannot access '/dev/nvidia*': No such file or directory

$ gcc --version | head -1;  gfortran --version;  mpicc --version;  clang --version | head -1; cmake --version | head -1
gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0
/bin/bash: line 1: gfortran: command not found
/bin/bash: line 1: mpicc: command not found
Ubuntu clang version 18.1.3 (1ubuntu1)
cmake version 3.28.3

$ python3 --version; python3 -c "import numpy; print('numpy', numpy.__version__)"
Python 3.13.18
numpy 2.5.3
$ python3 -c "import scipy"   ->  ModuleNotFoundError: No module named 'scipy'   (same for sympy, numba, matplotlib)

$ curl -sS -o /dev/null -w "pypi %{http_code} %{time_total}s\n" https://pypi.org/simple/nrpy/
pypi 200 0.045969s
$ pip download nrpy --no-deps -d bench/pipdl
Saved ./bench/pipdl/nrpy-2.2026.10-py3-none-any.whl
$ timeout 60 apt-get update | tail -2
Fetched 35.0 MB in 4s (8475 kB/s)
Reading package lists...
$ apt-cache policy gfortran libopenmpi-dev
gfortran:        Installed: (none)   Candidate: 4:13.2.0-7ubuntu1
libopenmpi-dev:  Installed: (none)   Candidate: 4.1.6-7ubuntu2

$ echo "local: $(date -u)"; curl -sI https://pypi.org/simple/pip/ | grep -i '^date'
local: Fri Dec 11 13:05:36 UTC 2026
date: Fri, 11 Dec 2026 13:05:36 GMT

$ ulimit -a   (excerpt)
stack size (kbytes, -s) 8192;  open files (-n) 20000;  max user processes (-u) 64269;  cpu time unlimited
```

## Things that failed while measuring

- `lspci`: `command not found` (GPU absence established from `nvidia-smi` and `/dev` only).
- `/usr/bin/time`: `ls: cannot access '/usr/bin/time': No such file or directory`.
- arXiv export API (`http://export.arxiv.org/api/query?search_query=...`): several author searches returned an HTML
  page with `503` or the 14-byte body `Rate exceeded.`, also after four retries 8 s apart. `id_list` queries and PDF
  downloads from arxiv.org worked. The literature worker shares the same outbound address, which is the likely cause.
- A long foreground `sleep` is rejected by the shell tool, so waiting has to be done with background jobs.

## Observed while doing the rest of the work

- A background command given a 10-minute limit was killed at the limit with its work unfinished (the first benchmark
  pass; tool message: "was stopped after reaching its background time limit"). So the cap is enforced as stated.
- Uptime at the end of the work was 1 h 13 min: the container was not reset during this session. Whether it survives
  between sessions was not tested.
- Oversubscribing the 4 cores is very costly with OpenMP: a 4-thread run sharing the machine with a 2-thread run
  slowed by a factor of about 35 (`prototype.md`).
- Repeated identical timings scatter by up to +-25% on an otherwise idle machine (`benchmark.md`); steal time in
  `/proc/stat` is about 1.4% since boot.

## What this means for a simulation campaign

- 4 cores, 13.35 GiB: memory is not a constraint for any axisymmetric grid considered in `estimate.md`
  (a 384 x 96 grid run by the generated BSSN code takes 0.25-0.39 GiB, see `benchmark.md`).
- No job can run longer than 2 hours, and nothing survives a container reset unless it has been copied out, so any
  run longer than about 1.5 hours has to be written as a chain of checkpointed segments with the checkpoints and
  results stored outside the container.
