"""Launch the isolated fictional laboratory in a local browser."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import webbrowser
from trace_mem.workspace import server

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--v6",action="store_true",help="Open the experimental lab with a separate persistent fictional profile")
    args=parser.parse_args()
    with TemporaryDirectory() as folder, server(Path(folder)/"fictional.json",args.port) as host:
        host.memory_lab=True
        if args.v6:
            from trace_mem.practice_v6 import open_practice
            host.v6_practice=open_practice(Path.home()/".trace-mem-v6-fictional-practice")
        url=f"http://127.0.0.1:{host.server_port}/lab"
        print(url,flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            host.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__=="__main__":
    main()
