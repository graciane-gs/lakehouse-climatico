import hashlib


def validar_coerencia_termica(temp_max: float, temp_min: float) -> str:
    return "OK" if temp_max >= temp_min else "ALERTA_AMPLITUDE"


def validar_precipitacao(precip_mm: float) -> bool:
    return 0.0 <= precip_mm <= 500.0


def gerar_hash_metricas(temp_max: float, temp_min: float, precip: float, vento: float) -> str:
    payload = f"{temp_max}|{temp_min}|{precip}|{vento}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def test_coerencia_termica_valida():
    assert validar_coerencia_termica(33.5, 21.0) == "OK"


def test_coerencia_termica_invalida():
    assert validar_coerencia_termica(18.0, 22.0) == "ALERTA_AMPLITUDE"


def test_plausibilidade_pluviometrica():
    assert validar_precipitacao(45.2) is True
    assert validar_precipitacao(-1.0) is False
    assert validar_precipitacao(620.0) is False


def test_idempotencia_hash_metricas():
    h1 = gerar_hash_metricas(30.1, 19.5, 12.0, 15.4)
    h2 = gerar_hash_metricas(30.1, 19.5, 12.0, 15.4)
    h3 = gerar_hash_metricas(30.2, 19.5, 12.0, 15.4)
    assert h1 == h2
    assert h1 != h3