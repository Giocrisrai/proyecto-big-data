"""Pruebas de scripts/verificar_entorno.py que no necesitan Spark ni servicios."""

import builtins

import verificar_entorno as ve


def test_check_informa_pass_y_fail(capsys):
    assert ve.check("ok", lambda: True) is True
    assert ve.check("falso", lambda: False) is False
    assert ve.check("excepcion", lambda: 1 / 0) is False
    salida = capsys.readouterr().out
    assert "[PASS] ok" in salida
    assert "[FAIL] falso" in salida
    assert "[FAIL] excepcion -> division by zero" in salida


def test_verificar_python():
    assert ve.verificar_python() is True  # el proyecto exige Python >= 3.11


def test_analytics_no_instala_paquetes_si_falta_psycopg2(monkeypatch, capsys):
    """Regresion: antes llamaba a 'pip install', que no existe en un venv de uv."""
    import_original = builtins.__import__

    def import_sin_psycopg2(nombre, *args, **kwargs):
        if nombre == "psycopg2":
            raise ImportError("simulado")
        return import_original(nombre, *args, **kwargs)

    def prohibido(*_a, **_k):
        raise AssertionError("verificar_entorno no debe lanzar subprocesos")

    monkeypatch.setattr(builtins, "__import__", import_sin_psycopg2)
    monkeypatch.setattr("subprocess.check_call", prohibido)
    monkeypatch.setattr("subprocess.run", prohibido)
    assert ve.verificar_analytics() is False
    assert "uv sync" in capsys.readouterr().out
