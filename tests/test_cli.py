import pytest

from policy_reserve.cli import main, read_policies

HEADER = "policy_id,face,interest,premium,qx,t"
ROW_1 = "P1,100000,0.03,1500.5,0.01;0.02;0.03,1"
ROW_2 = "P2,50000,0.04,700,0.05,0"


@pytest.fixture
def write_csv(tmp_path):
    def write(*lines):
        path = tmp_path / "policies.csv"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return str(path)

    return write


def test_ac16_1_reads_records_in_file_order_with_types(write_csv):
    records = read_policies(write_csv(HEADER, ROW_2, ROW_1))
    assert records == [
        {
            "policy_id": "P2",
            "face": 50000.0,
            "interest": 0.04,
            "premium": 700.0,
            "qx": [0.05],
            "t": 0,
        },
        {
            "policy_id": "P1",
            "face": 100000.0,
            "interest": 0.03,
            "premium": 1500.5,
            "qx": [0.01, 0.02, 0.03],
            "t": 1,
        },
    ]
    for record in records:
        assert all(type(record[name]) is float for name in ("face", "interest", "premium"))
        assert all(type(q) is float for q in record["qx"])
        assert type(record["t"]) is int


@pytest.mark.parametrize("column", HEADER.split(","))
def test_ac16_2_missing_column_is_named(write_csv, column):
    # Rename the column so that no other column name is lost from the header.
    header = ",".join("other" if name == column else name for name in HEADER.split(","))
    with pytest.raises(ValueError, match=rf"missing column: {column}$"):
        read_policies(write_csv(header, ROW_1))


@pytest.mark.parametrize("column", ["face", "interest", "premium", "qx", "t"])
@pytest.mark.parametrize("bad", ["", " ", "abc", "0.1;;0.2"])
def test_ac16_3_bad_value_names_line_and_column(write_csv, column, bad):
    values = dict(zip(HEADER.split(","), ROW_2.split(","), strict=True))
    values[column] = bad
    with pytest.raises(ValueError, match=rf"line 3: {column} "):
        read_policies(write_csv(HEADER, ROW_1, ",".join(values.values())))


@pytest.mark.parametrize("policy_id", ["", " ", "P1"])
def test_ac16_4_empty_or_repeated_policy_id_names_line(write_csv, policy_id):
    row = policy_id + ROW_2.removeprefix("P2")
    with pytest.raises(ValueError, match=r"line 3: .*policy_id"):
        read_policies(write_csv(HEADER, ROW_1, row))


def test_ac16_5_header_without_rows_is_rejected(write_csv):
    with pytest.raises(ValueError, match="no data rows"):
        read_policies(write_csv(HEADER))


def test_ac16_6_main_prints_count_and_returns_zero(write_csv, capsys):
    assert main([write_csv(HEADER, ROW_1, ROW_2)]) == 0
    captured = capsys.readouterr()
    assert captured.out == "read 2 policies\n"
    assert captured.err == ""


@pytest.mark.parametrize("case", ["missing", "bad value", "not utf-8", "oversized field"])
def test_ac16_7_main_reports_one_error_line_and_returns_one(tmp_path, capsys, case):
    path = tmp_path / "policies.csv"
    contents = {
        "bad value": f"{HEADER}\nP1,abc,0.03,1,0.01,0\n".encode(),
        "not utf-8": f"{HEADER}\n".encode() + b"\xff,1,0.03,1,0.01,0\n",
        "oversized field": f"{HEADER}\n{'x' * 200_000},1,0.03,1,0.01,0\n".encode(),
    }
    if case in contents:
        path.write_bytes(contents[case])
    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")
    assert captured.err.count("\n") == 1
    assert "Traceback" not in captured.err
