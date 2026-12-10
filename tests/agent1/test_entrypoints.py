"""Exercise module launching after moving Agent 1 into its own package."""
import json
import subprocess
import sys
import pytest


@pytest.mark.parametrize("module", ["src.agent1.cli", "src.cli"])
def test_module_entrypoint(module, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", module, "--root", str(tmp_path), "list"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    registry = json.loads(result.stdout)
    assert registry["sp500_price"]["symbol"] == "^GSPC"
    assert registry["us_10y_yield"]["series_id"] == "DGS10"
