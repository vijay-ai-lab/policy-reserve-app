import pytest

from policy_reserve.cli import main, read_policies

HEADER = "policy_id,face,interest,premium,qx,t"
ROW_1 = "P1,100000,0.03,1500.5,0.01;0.02;0.03,1"
ROW_2 = "P2,50000,0.05,0,1.0,0"


@pytest.fixture
def write_csv(tmp_path):
    def write(*lines):
        path = tmp_path / "policies.csv"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    return write


def test_ac6_1_reads_valid_rows_in_file_order(write_csv):
    records = read_policies(write_csv(HEADER, ROW_1, ROW_2))
    assert [tuple(record) for record in records] == [
        ("P1", 100000.0, 0.03, 1500.5, [0.01, 0.02, 0.03], 1),
        ("P2", 50000.0, 0.05, 0.0, [1.0], 0),
    ]
    for record in records:
        assert all(type(x) is float for x in (record.face, record.interest, record.premium))
        assert all(type(q) is float for q in record.qx)
        assert type(record.t) is int


@pytest.mark.parametrize("column", HEADER.split(","))
def test_ac6_2_missing_column_is_named(write_csv, column):
    keep = [i for i, name in enumerate(HEADER.split(",")) if name != column]
    lines = [",".join(line.split(",")[i] for i in keep) for line in (HEADER, ROW_1)]
    with pytest.raises(ValueError, match=rf"missing required column: {column}$"):
        read_policies(write_csv(*lines))


@pytest.mark.parametrize(
    ("column", "value"),
    [(column, value) for column in HEADER.split(",")[1:] for value in ("", "x")]
    + [("qx", "0.1;;0.2"), ("t", "1.5")],
)
def test_ac6_3_bad_value_names_line_and_column(write_csv, column, value):
    cells = dict(zip(HEADER.split(","), ROW_2.split(","), strict=True))
    cells[column] = value
    with pytest.raises(ValueError, match=rf"line 3: {column} "):
        read_policies(write_csv(HEADER, ROW_1, ",".join(cells.values())))


@pytest.mark.parametrize("policy_id", ["", " ", "P1"])
def test_ac6_4_empty_or_repeated_policy_id_names_line(write_csv, policy_id):
    row = policy_id + ROW_2.removeprefix("P2")
    with pytest.raises(ValueError, match="line 3: .*policy_id"):
        read_policies(write_csv(HEADER, ROW_1, row))


def test_ac6_5_header_without_rows_is_rejected(write_csv):
    with pytest.raises(ValueError, match="no data rows"):
        read_policies(write_csv(HEADER))


def test_ac6_6_main_reports_policy_count(write_csv, capsys):
    assert main([str(write_csv(HEADER, ROW_1, ROW_2))]) == 0
    captured = capsys.readouterr()
    assert captured.out == "read 2 policies\n"
    assert captured.err == ""


@pytest.mark.parametrize("case", ["missing", "invalid"])
def test_ac6_7_main_reports_one_error_line(write_csv, tmp_path, capsys, case):
    path = tmp_path / "absent.csv" if case == "missing" else write_csv(HEADER)
    assert main([str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")
    assert captured.err.count("\n") == 1
    assert "Traceback" not in captured.err
