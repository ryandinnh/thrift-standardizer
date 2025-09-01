from pathlib import Path
import json
import subprocess
import sys

def run_cli(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    script = repo_root / "standardize_listings.py"
    out = tmp_path / "merged.json"
    result = subprocess.run(
        [sys.executable, str(script),
         "--grailed", str(repo_root / "sample_data/grailed.json"),
         "--poshmark", str(repo_root / "sample_data/poshmark.json"),
         "--depop", str(repo_root / "sample_data/depop.json"),
         "-o", str(out)],
        check=True, capture_output=True, text=True
    )
    return out, result.stdout + result.stderr

def test_outputs(tmp_path):
    out, logs = run_cli(tmp_path)
    assert out.exists(), "merged.json should be created"
    data = json.loads(out.read_text())
    # Expect 6 items from our samples
    assert len(data) == 6
    # Poshmark 's_' should be removed
    posh_images = [img for item in data if item["Source"] == "poshmark" for img in item["item_images"]]
    assert all("/s_" not in url.split("/")[-1] for url in posh_images), "Poshmark images should not have s_ prefix"
    # Sizes uppercased
    assert all(item["item_size"] == item["item_size"].upper() for item in data if item["item_size"])
