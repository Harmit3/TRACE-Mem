"""Bounded local smoke with a temporary, explicitly approved fictional practice passage."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.reader_practice_v5 import ACTOR, approved, ask
from trace_mem.universal_store import ReviewedExcerpts


def main():
    day=date.today()
    with TemporaryDirectory() as folder:
        store=ReviewedExcerpts(Path(folder))
        key=approved(store,"The fictional kite workshop uses plum ribbons.",day.isoformat())
        for model in ("qwen2.5:7b-instruct-q4_K_M","llama3.2:3b"):
            for mode in ("standard","rag","trace"):
                result=ask(store,"Which ribbons does the fictional kite workshop use?",day,model,mode,None)
                if mode=="standard":
                    assert not result["selected"]
                else:
                    assert result["selected"]==[(key,"The fictional kite workshop uses plum ribbons.")]
                print(model,mode,result["answer"],result["usage"]["input_tokens"],result["usage"]["output_tokens"],flush=True)
        store.quarantine("unresolved")
        assert not store.visible(ACTOR)
        store.forget(key)
        store.resolve("unresolved")
        assert not ReviewedExcerpts(Path(folder)).visible(ACTOR)


if __name__=="__main__":
    main()
