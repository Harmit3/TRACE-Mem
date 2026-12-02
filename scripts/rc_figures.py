"""Regenerate the release research figure and aggregate table from archived measurements."""
from pathlib import Path
import json
import matplotlib.pyplot as plt

OUT=Path("research/universal_rc")
def read(name):return json.loads(Path(name).read_bytes())

def main():
    v6=read("research/universal_v6/results.json")
    v7=read("research/universal_v7/results.json")
    v8=read("research/universal_v8/external.json")
    scale=read("research/universal_v8/summary.json")
    controls=read("research/universal_v8/controls.json")
    intervals=read("reproducibility/data/frozen-reference.json")
    if "intervals" not in intervals:intervals=read("results/universal-rc/reproduced/reproduced.json")
    contrasts=[r for r in intervals["intervals"] if r["step"]==30 and r["budget"]==50 and r["left"]=="T2" and r["right"]=="H-paced"]
    assert len(contrasts)==2
    scored=[scale["trace"]["direct_exact"],scale["rag"]["typed_exact"],scale["trace"]["typed_exact"],sum(r["sql"]==r["expected"] for r in controls)]
    assert scored==[5,16,16,19]
    aggregates=dict(controller=contrasts,large_history=dict(questions=20,correct=scored,arms=["Direct","RAG + typed","Expanded + typed","SQL full scope"]),
                    external={k:{"v5":v6[k]["arms"]["v5"]["failure_inclusive"],"bm25":v6[k]["arms"]["bm25"]["failure_inclusive"],
                                 "v6":v6[k]["arms"]["v6"]["failure_inclusive"],"v7":v7[k]["arms"]["reasoning"]["failure_inclusive"],"v8":r["score"]} for k,r in v8.items()},
                    v4_combined=read("research/universal_v4/aggregate.json")["dual"]["failure_inclusive_macro_fama"])
    (OUT/"aggregate.json").write_text(json.dumps(aggregates,indent=2)+"\n")
    fig,(a,b)=plt.subplots(1,2,figsize=(10,3.4),layout="constrained")
    for i,r in enumerate(contrasts):
        x=100*r["difference"]
        a.errorbar(x,i,xerr=[[x-100*r["lower"]],[100*r["upper"]-x]],fmt="o",color="#126457",capsize=4)
    a.axvline(0,color="0.6",linestyle=":");a.set_yticks(range(2),[r["mode"] for r in contrasts])
    a.set(xlabel="Difference in percentage points (95% interval)",title="Controller vs paced heuristic")
    bars=b.barh(aggregates["large_history"]["arms"],scored,color="#286957")
    b.bar_label(bars,padding=3);b.set(xlim=(0,22),xlabel="Exact answers of 20",title="Fictional long histories")
    fig.savefig(OUT/"comparison.png",dpi=170);plt.close(fig)
if __name__=="__main__":main()
