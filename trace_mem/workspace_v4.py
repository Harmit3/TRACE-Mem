"""Launch the opt-in V4 acquisition preview with a dedicated local practice profile."""
from argparse import ArgumentParser
from pathlib import Path
import webbrowser

from trace_mem.workspace import server


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()
    path = Path.home() / ".trace-mem-v4-practice" / "memory.json"
    with server(path, args.port) as srv:
        srv.universal_preview = True
        url = f"http://127.0.0.1:{srv.server_port}/v4"
        print(url, flush=True)
        if args.open_browser:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
