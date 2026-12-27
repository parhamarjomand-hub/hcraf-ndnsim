"""One-shot namespace qualification; no study or dataset authorization."""
from pathlib import Path
import hashlib
import json

root = Path("v282_source")
mf = root / "MANIFEST278.json"
sha = lambda b: hashlib.sha256(b).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

need(sha(mf.read_bytes()) == "2583613ffca22257f1febb281b09547fd0efabc4c797efed349a2ba2efd75a0a", "exact v0.55.00 manifest required")
m = json.loads(mf.read_bytes())
need(m["version"] == "0.55.00" and m["execution_authorized"] is False
     and m["study_execution_authorized"] is False
     and m["native_execution_verified"] is False, "parent authorization locks")
files = {str(p.relative_to(root)): sha(p.read_bytes()) for p in root.rglob("*")
         if p.is_file() and p != mf and "__pycache__" not in p.parts}
need(files == m["files"], "parent source manifest")
name = "fixtures300/hcraf-security-scope300.cc"
p = root / name
old = p.read_bytes()
need(sha(old) == "4419c808c8f0aa801e2e4ba8c6ec2a0dbbb2e728ded302f70d888ebc9cf1cd0e", "old fixture pin")
new = old
for src, dst in (
    (b"auto a=nfd::CommandAuthenticator::create();", b"auto a=::nfd::CommandAuthenticator::create();"),
    (b"  nfd::ConfigFile cf;", b"  ::nfd::ConfigFile cf;"),
):
    need(new.count(src) == 1, "exact namespace fix anchor")
    new = new.replace(src, dst, 1)
need(sha(new) == "f7bda21b08e3c82c69f7d3169804f02cfef55fd885b252610c5f3e558b49f27a", "fixed fixture pin")
ref = root / "WORKFLOW_REF282.txt"
before = ref.read_bytes()
need(before.count(b"v0.55.00.yml@refs/heads/main") == 1, "workflow ref")
after = before.replace(b"v0.55.00.yml@refs/heads/main", b"v0.55.01.yml@refs/heads/main", 1)
# Write only after verifying all pins and anchors.
p.write_bytes(new)
ref.write_bytes(after)
files[name] = sha(new)
files[ref.name] = sha(after)
m.update(version="0.55.01", status="PROTECTED_CONSOLIDATED_NAMESPACE_FIX_ONLY", files=files)
mf.write_text(json.dumps(m, sort_keys=True, indent=2) + "\n")
print("SEALED v0.55.01: two namespace qualifications; no study authorization")
