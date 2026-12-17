"""Test the real launcher services without installing a client."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
from lab import serve

with serve():
    subprocess.run(["dotnet", "run", "--project", str(root/"smoke"),
                    "-p:NuGetAudit=false", *sys.argv[1:]],check=True)
