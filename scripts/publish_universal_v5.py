"""Publish aggregate research tables only. Raw predictions and external corpus files stay local."""
import json
from pathlib import Path
import shutil

from scripts.components_universal_v5 import OUT
from scripts.run_memora import write


def load(p):
    return json.loads(p.read_bytes())


def main():
    dest=Path("research/universal_v5")
    report=load(OUT/"report.json")
    cards=[dict(name="Memora",note="Reviewed fields from one development persona, 151 sessions and 15 questions. FAMA includes every failed question as zero.",
         headers=["Condition","FAMA","Pairs delivered / 79"],rows=[[arm,round(v["failure_inclusive_macro_fama"],3),v["retrieved"]]
              for arm,v in report["arms"].items()])]
    for dataset,title,unit in (("locomo","LoCoMo","Mean official QA score"),("longmemeval","LongMemEval","Accuracy")):
        f=OUT/(dataset+"-summary.json")
        if f.exists():
            result=load(f)
            cards.append(dict(name=title,note=("Four fixed questions from one complete development conversation."
                if dataset=="locomo" else "Fourteen previously examined histories. Transcript diagnostics have broader evidence access. Managed incomplete histories count as failures."),
                headers=["Condition",unit,"Questions","Turn recall"],rows=[[k,round(v["score"],3),v["questions"],
                f"{v['evidence_hits']}/{v['evidence_total']}"] for k,v in result["modes"].items()]))
            write(dest/f.name,result)
    write(dest/"dashboard.json",cards)
    for filename in ("report.json","questions.csv","stages.csv","diagnosis.json"):
        if (OUT/filename).exists():
            shutil.copyfile(OUT/filename,dest/filename)
    if (OUT/"lab-pilot.json").exists():
        write(dest/"lab-pilot.json",[{k:v for k,v in row.items() if k not in ("question","answer","expected")}
                                      for row in load(OUT/"lab-pilot.json")])
    shutil.copyfile(OUT/"components/summary.json",dest/"acquisition.json")


if __name__=="__main__":
    main()
