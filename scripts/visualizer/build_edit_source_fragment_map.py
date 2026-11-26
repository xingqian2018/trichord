import json
import os
import tempfile
from pathlib import Path

import lance
import yaml

TABLE = "gs://nv-00-10206-lancedb/prod/image/image_edit_pairs.lance"
OUT = Path(__file__).resolve().parent / "edit_source_fragment_map.json"

cfg = yaml.safe_load(open(os.path.expanduser("~/.config/dir/config.yaml")))
key = json.loads(cfg["gcp"]["service_account_profiles"]["team-gcs-cosmos"]["json_string"])
tf = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
json.dump(key, tf)
tf.close()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = tf.name

dataset = lance.dataset(TABLE, storage_options={"client_max_retries": "15", "client_retry_timeout": "300"})
table = dataset.to_table(columns=["source_dataset", "source_image_uri"], with_row_address=True)
datasets = {}
for source, uri, address in zip(table.column("source_dataset").to_pylist(), table.column("source_image_uri").to_pylist(), table.column("_rowaddr").to_pylist()):
    if uri is None:
        continue
    entry = datasets.setdefault(source, {"rows": 0, "fragments": {}})
    fragment = str(address >> 32)
    entry["rows"] += 1
    entry["fragments"][fragment] = entry["fragments"].get(fragment, 0) + 1
OUT.write_text(json.dumps({"main_table": TABLE, "table_version": dataset.version, "datasets": datasets}, ensure_ascii=False))
os.unlink(tf.name)
print(len(datasets), sum(d["rows"] for d in datasets.values()), dataset.version)
