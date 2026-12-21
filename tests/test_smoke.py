from policy_reserve import smoke


def test_smoke_passes_on_correct_implementation(capsys):
    assert smoke.main() == 0
    assert "SMOKE OK" in capsys.readouterr().out


def test_smoke_fails_when_reserve_is_wrong(monkeypatch, capsys):
    monkeypatch.setattr(smoke, "prospective_reserve", lambda *args, **kwargs: 1.0)
    assert smoke.main() == 1
    assert "SMOKE FAIL" in capsys.readouterr().out
