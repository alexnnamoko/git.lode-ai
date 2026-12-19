from lode.harness.audit_storage import append_record, load_records, clear_records


def test_audit_jsonl_survives_reload_and_clear(tmp_path):
    path=tmp_path/"audit.jsonl"
    append_record({"execution_id":"e1","status":"COMPLETED"},path)
    append_record({"execution_id":"e2","status":"FAILED"},path)
    assert [r["execution_id"] for r in load_records(path)]==["e1","e2"]
    clear_records(path)
    assert load_records(path)==[]
