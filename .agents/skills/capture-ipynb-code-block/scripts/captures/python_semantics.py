"""Read BasedPyright's semantic tokens for notebook cells without executing them."""

from itertools import accumulate
import json
from pathlib import Path
from queue import Empty, Queue
import subprocess
import sys
from threading import Thread
from time import monotonic
from uuid import uuid4


class LanguageServer:
    def __init__(self, process):
        self.process = process
        self.messages = Queue()
        self.request_id = 0
        Thread(target=self.read_messages, daemon=True).start()

    def read_messages(self):
        try:
            stream = self.process.stdout
            while header := stream.readline():
                headers = {}
                while header.strip():
                    name, value = header.split(b":", 1)
                    headers[name.lower()] = value.strip()
                    header = stream.readline()
                self.messages.put(json.loads(stream.read(int(headers[b"content-length"]))))
        except (KeyError, OSError, ValueError) as error:
            self.messages.put(error)
        finally:
            self.messages.put(None)

    def send(self, **message):
        body = json.dumps({"jsonrpc": "2.0", **message}).encode("utf-8")
        self.process.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body)
        self.process.stdin.flush()

    def request(self, method, params):
        self.request_id += 1
        self.send(id=self.request_id, method=method, params=params)
        deadline = monotonic() + 45
        while True:
            try:
                message = self.messages.get(timeout=max(0, deadline - monotonic()))
            except Empty as error:
                raise ValueError(f"BasedPyright timed out during {method}") from error
            if message is None or isinstance(message, Exception):
                raise ValueError(f"BasedPyright stopped while handling {method}") from message
            if "method" in message and "id" in message:
                if message["method"] == "workspace/configuration":
                    settings = {
                        "python": {"pythonPath": sys.executable},
                        "basedpyright": {"analysis": {"diagnosticMode": "openFilesOnly"}},
                    }
                    result = [settings.get(item.get("section")) for item in message["params"]["items"]]
                    self.send(id=message["id"], result=result)
                else:
                    self.send(id=message["id"], error={"code": -32601, "message": "Method not supported"})
            elif message.get("id") == self.request_id:
                if "error" in message:
                    raise ValueError(f"BasedPyright {method}: {message['error']['message']}")
                return message.get("result")


def semantic_spans(root, notebook, cells):
    """Return one semantic span map per cell, keyed by Unicode character offset."""
    if not any(cell.strip() for cell in cells):
        return [{} for _ in cells]

    launcher = Path(sys.executable).with_name(
        "basedpyright-langserver.exe" if sys.platform == "win32" else "basedpyright-langserver"
    )
    if not launcher.is_file():
        raise ValueError("Install BasedPyright in the Python environment running the exporter")

    # Open a virtual Python document next to the notebook for relative import resolution.
    # Blank lines between cells keep source locations stable without executing any cells.
    uri = notebook.with_name(f".capture-{uuid4().hex}.py").as_uri()
    document = {"uri": uri}
    code = "\n\n".join(cells)
    capabilities = {
        "workspace": {"configuration": True},
        "general": {"positionEncodings": ["utf-16"]},
        "textDocument": {
            "semanticTokens": {
                "requests": {"full": True},
                "tokenTypes": ["namespace", "class", "type", "function", "method", "variable", "parameter", "property"],
                "tokenModifiers": [],
                "formats": ["relative"],
            }
        },
    }
    with subprocess.Popen(
        [str(launcher), "--stdio"], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as process:
        server = LanguageServer(process)
        try:
            initialized = server.request("initialize", {
                "processId": None, "rootUri": root.as_uri(), "capabilities": capabilities,
            })
            legend = initialized["capabilities"]["semanticTokensProvider"]["legend"]["tokenTypes"]
            server.send(method="initialized", params={})
            server.send(method="textDocument/didOpen", params={
                "textDocument": {**document, "languageId": "python", "version": 1, "text": code},
            })
            result = server.request("textDocument/semanticTokens/full", {"textDocument": document})
            server.request("shutdown", None)
            server.send(method="exit")
            process.wait(timeout=5)
        except (KeyError, TypeError, subprocess.TimeoutExpired) as error:
            raise ValueError(f"Invalid response from BasedPyright for {notebook.name}: {error}") from error
        finally:
            if process.poll() is None:
                process.stdin.close()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    return split_spans(code, cells, (result or {}).get("data", []), legend)


def split_spans(code, cells, data, legend):
    """Decode relative UTF-16 positions and map them back to their original cells."""
    lines = code.split("\n")
    line_offsets = list(accumulate((len(line) + 1 for line in lines), initial=0))
    cell_ends = list(accumulate((len(cell) + 2 for cell in cells), initial=0))
    spans = [{} for _ in cells]
    line = column = cell = 0
    for delta_line, delta_column, length, kind, _ in zip(*[iter(data)] * 5, strict=True):
        line += delta_line
        column = delta_column if delta_line else column + delta_column
        encoded = lines[line].encode("utf-16-le")
        offset = line_offsets[line] + len(encoded[:column * 2].decode("utf-16-le"))
        value = encoded[column * 2:(column + length) * 2].decode("utf-16-le")
        while offset >= cell_ends[cell + 1]:
            cell += 1
        spans[cell][offset - cell_ends[cell]] = (value, legend[kind])
    return spans
