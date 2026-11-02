"""Execute every notebook cell in a fresh IPython process and retain real outputs.

An in-process shell avoids opening local network/IPC sockets, which can be
blocked by managed hosts. The resulting notebook is also runnable in Jupyter.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT = Path(__file__).resolve().parents[1]


def execute():
    path = ROOT / "notebooks/final_analysis.ipynb"
    if not path.exists():
        raise FileNotFoundError("Run python scripts/build_notebook.py first.")
    notebook = nbformat.read(path, as_version=4)
    start = time.monotonic()
    shell = InteractiveShell.instance()
    original_cwd = Path.cwd()
    count = 0
    try:
        os.chdir(ROOT / "notebooks")
        for cell in notebook.cells:
            if cell.cell_type != "code":
                continue
            count += 1
            with capture_output(stdout=True, stderr=True, display=True) as captured:
                result = shell.run_cell(cell.source, store_history=True)
            if result.error_before_exec or result.error_in_exec:
                raise RuntimeError(f"Notebook cell {count} failed:\n{captured.stdout}\n{captured.stderr}") from (result.error_before_exec or result.error_in_exec)
            cell.execution_count = count
            cell.outputs = []
            if captured.stdout:
                cell.outputs.append(nbformat.v4.new_output("stream", name="stdout", text=captured.stdout))
            if captured.stderr:
                cell.outputs.append(nbformat.v4.new_output("stream", name="stderr", text=captured.stderr))
            for rich in captured.outputs:
                cell.outputs.append(nbformat.v4.new_output("display_data", data=rich.data, metadata=rich.metadata))
    finally:
        os.chdir(original_cwd)
    temporary = path.with_name("." + path.name + ".tmp")
    nbformat.write(notebook, temporary)
    temporary.replace(path)
    errors = [output for cell in notebook.cells if cell.cell_type == "code"
              for output in cell.get("outputs", []) if output.output_type == "error"]
    assert not errors, "The executed notebook contains errors."
    receipt = {"executed_utc": datetime.now(timezone.utc).isoformat(),
        "code_cells_executed": sum(cell.cell_type == "code" for cell in notebook.cells),
        "error_outputs": len(errors), "duration_seconds": round(time.monotonic() - start, 2),
        "fresh_process": True, "all_cells_executed_in_order": True,
        "execution_method": "In-process IPython shell; managed host blocks local kernel sockets"}
    (ROOT / "outputs/notebook_execution.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    execute()
