"""Test the real launcher services without installing a client."""
import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
from lab import serve

with serve(0, login=0, status=0) as origin:
    os.environ['BESPIN_SMOKE_PORT'] = origin.rsplit(':',1)[1]
    subprocess.run(["dotnet", "run", "--project", str(root/"smoke"),
                    "-p:NuGetAudit=false", *sys.argv[1:]],check=True)
