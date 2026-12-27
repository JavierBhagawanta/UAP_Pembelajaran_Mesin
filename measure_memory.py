"""Run actual Flask inference in a fresh process and report process peak RAM.
Use: pdm run python measure_memory.py
No prediction is simulated. This is NOT a container memory certification.
"""
from __future__ import annotations
import argparse
import ctypes
import datetime
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
def peak_mib():
    if os.name == "nt":
        from ctypes import wintypes
        class Counters(ctypes.Structure):
            _fields_ = [("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD),
                        *[(n,ctypes.c_size_t) for n in (
                            "PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage",
                            "QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
                            "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]]
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        psapi=ctypes.WinDLL("psapi",use_last_error=True)
        kernel.GetCurrentProcess.restype=wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype=wintypes.BOOL
        c=Counters(); c.cb=ctypes.sizeof(c)
        if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(c),c.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return c.PeakWorkingSetSize/(1024**2)
    import resource
    n=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return n/(1024**2 if sys.platform=="darwin" else 1024)

def probe(repeats):
    # Same thread limits as deployment, set before importing TensorFlow.
    for key in ("TF_NUM_INTRAOP_THREADS","TF_NUM_INTEROP_THREADS","OMP_NUM_THREADS"):
        os.environ.setdefault(key,"1")
    os.environ.setdefault("CUDA_VISIBLE_DEVICES","-1")
    import app as web
    samples=sorted((ROOT/"frontend/public/specimens").glob("*.webp"))
    if len(samples)!=5:raise RuntimeError("Lima contoh kelas tidak tersedia.")
    report={"measured_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "python":platform.python_version(),"os":platform.platform(),
            "scope":"single-process Flask test client, actual models, sequential requests",
            "repeats":repeats,"measurements":[]}
    report["measurements"].append({"stage":"app_import","peak_process_MiB":round(peak_mib(),2)})
    with web.app.test_client() as client:
        for repeat in range(repeats):
            for sample in samples:
                start=time.perf_counter()
                response=client.post("/api/predict",data={"image":(io.BytesIO(sample.read_bytes()),sample.name)})
                data=response.get_json()
                if response.status_code!=200 or not data or not data.get("validation",{}).get("accepted") or len(data.get("models",[]))!=2:
                    raise RuntimeError(f"{sample.name}: inference failed, HTTP {response.status_code}: {data}")
                report["measurements"].append({
                    "stage":f"round_{repeat+1}/{sample.name}",
                    "seconds":round(time.perf_counter()-start,3),
                    "peak_process_MiB":round(peak_mib(),2),
                    "models":[{"name":m["name"],"prediction":m["labelId"],"confidence":m["confidence"]} for m in data["models"]]})
                print(sample.name,"peak",round(peak_mib(),2),"MiB",flush=True)
    report["peak_process_MiB"]=round(peak_mib(),2)
    report["interpretation"]=(
        "Peak process memory alone meets/exceeds 512 MiB; a 512 MiB service is unsuitable."
        if report["peak_process_MiB"]>=512 else
        "Below 512 MiB in this local process only; container/runtime overhead, image size and platform testing are still required.")
    report["limitations"]="OS peak working set / ru_maxrss; not total container usage. Small training samples; no concurrent load. Hardware and OS differ from hosting."
    (ROOT/"memory_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(report["interpretation"]); print("Report: memory_report.json")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repeats",type=int,choices=range(1,6),default=2)
    parser.add_argument("--probe",action="store_true",help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.probe:probe(args.repeats)
    else:
        result=subprocess.run([sys.executable,str(Path(__file__).resolve()),"--probe","--repeats",str(args.repeats)],cwd=ROOT)
        if result.returncode:
            print("Pengukuran belum selesai. Periksa dependensi/error di atas; jangan menganggap hosting sudah cocok.",file=sys.stderr)
        raise SystemExit(result.returncode)
if __name__=="__main__":main()
