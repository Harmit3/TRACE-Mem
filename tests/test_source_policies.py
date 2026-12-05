from collections import Counter

from scripts.source_conversations import clean
from scripts.source_interventions import bm25
from scripts.source_override import compare,fit_guard
from scripts.source_utility import summarize


def test_bm25_and_quote_removal():
    a,b=bm25([Counter(["apple"]),Counter(["pear"])],["apple"])
    assert a>b
    assert clean("> answer label\nA reply @someone https://example.org")=="A reply"


def test_next_eligible_outcome_and_override_cost():
    rows=[dict(base="a",alternate="b",gold=["a"],votes=0,input=4,output=1,seconds=.1),
          dict(base="c",alternate="b",gold=["b"],votes=2,input=4,output=1,seconds=.1)]
    assert summarize(rows,[0])["next_hits"]==1
    guarded=compare(rows,fit_guard(rows),[0,1])
    assert guarded["learned"]["correct"]==2
    assert guarded["learned"]["calls"]==2 and guarded["learned"]["input"]==8
    assert guarded["learned"]["prevented_harms"]==1
