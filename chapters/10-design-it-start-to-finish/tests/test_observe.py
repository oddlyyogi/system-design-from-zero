import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "app"))
from observe import JsonFormatter


def test_json_log_line():
    record = logging.makeLogRecord({"msg": "hi", "levelname": "INFO"})
    record.fields = {"request_id": "abc", "status": 302}
    line = json.loads(JsonFormatter().format(record))
    assert line["msg"] == "hi"
    assert line["request_id"] == "abc"
    assert line["status"] == 302
