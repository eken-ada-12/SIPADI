import json
from pathlib import Path
from ml.config import INDEX_TO_LABEL_ID, LABEL_ID_TO_INDEX, LABEL_NAMES

def test_index_6_is_blas_label_7():
    assert INDEX_TO_LABEL_ID[6] == 7
    assert LABEL_ID_TO_INDEX[7] == 6
    assert "Blas" in LABEL_NAMES[7]

def test_class_names_json_if_exists():
    p = Path("models/class_names.json")
    if not p.exists():
        return
    data = json.loads(p.read_text(encoding="utf-8"))
    by_index = {d["index"]: d for d in data}
    assert by_index[6]["label_id"] == 7
    assert by_index[6]["name"] == LABEL_NAMES[7]
