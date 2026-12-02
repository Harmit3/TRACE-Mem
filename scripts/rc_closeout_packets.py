"""Create role-separated local handoffs without modifying the verified RC source ZIP."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import json

DOC=Path("docs/rc-closeout")
BASE=Path("results/universal-rc")
OUT=Path("results/rc-closeout/handoff")
SOURCE=BASE/"TRACE-Mem-Universal-RC-source.zip"
DIGEST="060634474b0a59a6d119d1d308681726b212241595f717218304e12d710aae12"

def pack(name,files):
    dest=OUT/name
    with ZipFile(dest,"w",compression=ZIP_DEFLATED) as z:
        for member,src in files.items():z.write(src,member)
    with ZipFile(dest) as z:
        if z.testzip() or set(z.namelist())!=set(files):raise ValueError("Invalid packet")
        for member,src in files.items():
            if z.read(member)!=src.read_bytes():raise ValueError("Payload changed")
    return dest

def main():
    if sha256(SOURCE.read_bytes()).hexdigest()!=DIGEST:raise ValueError("Wrong RC source ZIP")
    OUT.mkdir(parents=True,exist_ok=True)
    packs=[pack("Windows-tester.zip",{SOURCE.name:SOURCE,"START-HERE.md":DOC/"START-HERE.md",
          "WINDOWS-TESTER.md":DOC/"WINDOWS-TESTER.md","source.sha256":SOURCE.with_suffix(".sha256")})]
    packs.append(pack("Independent-author.zip",{"AUTHOR.md":DOC/"AUTHOR.md","blank-worksheets.json":DOC/"blank-worksheets.json"}))
    for role in ("review-a","review-b"):
        form=BASE/"v8-review"/"blind"/role/"form.jsonl"
        rows=[json.loads(l) for l in form.read_text().splitlines()]
        required={"blind_id","question","authorized_context","answer","semantic","reason"}
        if len(rows)!=80 or any(set(r)!=required or r["semantic"] is not None or r["reason"] is not None for r in rows):raise ValueError("Invalid blank review form")
        packs.append(pack("V8-"+role+".zip",{"REVIEWER.md":DOC/"REVIEWER.md","form.jsonl":form}))
    (OUT/"handoff.sha256").write_text("".join(sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in packs))
    print("Prepared four separate packets. The steward retains the original key and mapping.")

if __name__=="__main__":main()
