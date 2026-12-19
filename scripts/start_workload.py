"""Select a server Android workload for Vero or local video rendering."""
import argparse
import re
import subprocess
import time
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--server",default="127.0.0.1:26555")
    p.add_argument("--apk",type=Path,default=Path("apps/prismcad-demo.apk"))
    p.add_argument("--package",default="com.example.prismcad")
    p.add_argument("--activity",default=".MainActivity")
    p.add_argument("--mode",choices=["vero","video"],default="vero")
    a=p.parse_args()
    def adb(*args):
        return subprocess.run(["adb","-s",a.server,*args],check=True,capture_output=True,text=True,timeout=120).stdout.strip()
    if not a.apk.is_file(): p.error("APK does not exist")
    if ":" in a.server:
        subprocess.run(["adb","connect",a.server],check=True,timeout=15)
    for _ in range(60):
        try:
            if adb("shell","getprop","sys.boot_completed")=="1": break
        except subprocess.CalledProcessError:
            if ":" in a.server:
                subprocess.run(["adb","connect",a.server],capture_output=True,timeout=15)
        time.sleep(2)
    else: raise SystemExit("Android boot timeout")
    old=adb("shell","getprop","cloud.app")
    if old not in ("", "none") and re.fullmatch(r"[\w.]+",old):
        adb("shell","am","force-stop",old)
    print(adb("install","-t","-r",str(a.apk)))
    adb("shell","am","force-stop",a.package)
    adb("shell","setprop","cloud.app",a.package if a.mode=="vero" else "none")
    print(adb("shell","am","start","-n",a.package+"/"+a.activity))
    print("Now connect the Vero client." if a.mode=="vero" else "Now open scrcpy on this server serial.")


if __name__=="__main__": main()
