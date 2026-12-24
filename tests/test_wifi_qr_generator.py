import sys

import pytest

from wifi_qr_generator import build_wifi_payload, escape_wifi_value, main, save_qr_png


def test_wpa_payload():
    assert (
        build_wifi_payload("HomeNet", "secret123")
        == "WIFI:T:WPA;S:HomeNet;P:secret123;H:false;;"
    )


def test_open_network_has_no_password_field():
    assert (
        build_wifi_payload("Cafe", security="nopass")
        == "WIFI:T:nopass;S:Cafe;H:false;;"
    )


def test_hidden_network_flag():
    assert ";H:true;;" in build_wifi_payload("Net", "password1", hidden=True)


def test_special_characters_are_escaped():
    assert escape_wifi_value('a;b,c"d:e\\f') == 'a\\;b\\,c\\"d\\:e\\\\f'
    payload = build_wifi_payload("My;Net", "p:ssword1")
    assert "S:My\\;Net" in payload
    assert "P:p\\:ssword1" in payload


def test_empty_ssid_rejected():
    with pytest.raises(ValueError):
        build_wifi_payload("  ", "pw")


def test_ssid_length_limit():
    assert build_wifi_payload("a" * 32, "password1").startswith("WIFI:T:WPA;S:")
    with pytest.raises(ValueError):
        build_wifi_payload("a" * 33, "password1")


def test_unknown_security_rejected():
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "pw", security="WPA3")


def test_wep_key_rules():
    assert (
        build_wifi_payload("Net", "abcde", security="WEP")
        == "WIFI:T:WEP;S:Net;P:abcde;H:false;;"
    )
    assert build_wifi_payload("Net", "0123456789", security="WEP")
    assert build_wifi_payload("Net", "0123456789abc", security="WEP")
    assert build_wifi_payload(
        "Net", "0123456789abcdef0123456789", security="WEP"
    )
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "abc", security="WEP")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "toolongpassword!", security="WEP")


def test_password_rules():
    with pytest.raises(ValueError):
        build_wifi_payload("Net", security="WPA")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "pw", security="nopass")


def test_control_characters_rejected():
    with pytest.raises(ValueError):
        build_wifi_payload("My\nNet", "password1")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "pass\tword1")


def test_wpa_password_length():
    assert build_wifi_payload("Net", "12345678")
    assert build_wifi_payload("Net", "a" * 63)
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "short")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "a" * 64)


def test_wpa_password_must_be_printable_ascii():
    assert build_wifi_payload("Net", "pass word!")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "pässword1")
    with pytest.raises(ValueError):
        build_wifi_payload("Net", "password\x7f1")


def test_security_is_case_insensitive():
    assert build_wifi_payload("Net", "password1", security="wpa").startswith("WIFI:T:WPA;")


def test_cli_prints_payload(capsys):
    assert main(["HomeNet", "secret123"]) == 0
    assert "WIFI:T:WPA;S:HomeNet;P:secret123;H:false;;" in capsys.readouterr().out


def test_save_qr_png_without_qrcode(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "qrcode", None)
    with pytest.raises(RuntimeError, match="qrcode"):
        save_qr_png(
            "WIFI:T:WPA;S:Net;P:password1;H:false;;", str(tmp_path / "out.png")
        )


def test_save_qr_png_creates_output_folder(monkeypatch, tmp_path):
    import types
    from pathlib import Path

    fake = types.ModuleType("qrcode")
    fake.make = lambda payload: types.SimpleNamespace(
        save=lambda path: Path(path).write_bytes(b"png")
    )
    monkeypatch.setitem(sys.modules, "qrcode", fake)
    target = tmp_path / "qr" / "nested" / "wifi.png"
    save_qr_png("WIFI:T:WPA;S:Net;P:password1;H:false;;", str(target))
    assert target.read_bytes() == b"png"


def test_cli_reports_unwritable_output(monkeypatch, capsys):
    import wifi_qr_generator

    def fail(payload, output_path):
        raise OSError("disk full")

    monkeypatch.setattr(wifi_qr_generator, "save_qr_png", fail)
    assert main(["HomeNet", "secret123", "--output", "wifi.png"]) == 2
    assert "error: disk full" in capsys.readouterr().err


def test_cli_reports_bad_input(capsys):
    assert main(["", "pw"]) == 2
    assert "error:" in capsys.readouterr().err
