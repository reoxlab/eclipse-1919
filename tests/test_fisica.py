"""Tests de la física del eclipse de 1919."""

import math

import pytest

from eclipse_1919.fisica import (
    PRINCIPE_ARCSEC,
    PRINCIPE_ERROR_ARCSEC,
    SOBRAL_ARCSEC,
    SOBRAL_ERROR_ARCSEC,
    deflexion_limbo_solar_arcsec,
    deflexion_newton_rad,
    deflexion_rg_rad,
    desviacion_entre_medida_y_prediccion,
    radianes_a_arcsec,
    resumen_casos,
)


def test_deflexion_rg_limbo_solar():
    """La relatividad general predice 1,75 segundos de arco en el limbo solar."""
    limbo = deflexion_limbo_solar_arcsec()
    assert limbo["rg_arcsec"] == pytest.approx(1.75, abs=0.01)


def test_deflexion_newton_limbo_solar():
    """Newton predice la mitad: 0,87 segundos de arco en el limbo solar."""
    limbo = deflexion_limbo_solar_arcsec()
    assert limbo["newton_arcsec"] == pytest.approx(0.87, abs=0.01)
    assert limbo["cociente"] == pytest.approx(2.0, abs=0.001)


def test_deflexion_decrece_con_el_parametro_de_impacto():
    """A mayor distancia de máximo acercamiento, menor desviación (1/b)."""
    cerca = deflexion_rg_rad(6.9634e8)
    lejos = deflexion_rg_rad(2 * 6.9634e8)
    assert lejos == pytest.approx(cerca / 2.0)


def test_conversion_radianes_arcsec():
    """Un radián son 206265 segundos de arco, aproximadamente."""
    assert radianes_a_arcsec(1.0) == pytest.approx(206265, abs=1)
    assert radianes_a_arcsec(0.0) == 0.0


def test_valores_medidos_1919():
    """Sobral 1,98″ ± 0,12″ y Príncipe 1,61″ ± 0,30″ (Dyson et al., 1920)."""
    assert SOBRAL_ARCSEC == 1.98
    assert SOBRAL_ERROR_ARCSEC == 0.12
    assert PRINCIPE_ARCSEC == 1.61
    assert PRINCIPE_ERROR_ARCSEC == 0.30


def test_medidas_compatibles_con_einstein_no_con_newton():
    """Ambas medidas caen cerca de 1,75″ y lejos de 0,87″."""
    limbo = deflexion_limbo_solar_arcsec()
    for medida in (SOBRAL_ARCSEC, PRINCIPE_ARCSEC):
        assert abs(medida - limbo["rg_arcsec"]) < abs(medida - limbo["newton_arcsec"])


def test_desviacion_relativa():
    """Sobral midió ~13 % por encima y Príncipe ~8 % por debajo de 1,75″."""
    limbo = deflexion_limbo_solar_arcsec()
    assert desviacion_entre_medida_y_prediccion(
        SOBRAL_ARCSEC, limbo["rg_arcsec"]) == pytest.approx(13.1, abs=0.2)
    assert desviacion_entre_medida_y_prediccion(
        PRINCIPE_ARCSEC, limbo["rg_arcsec"]) == pytest.approx(-8.1, abs=0.2)


def test_parametros_invalidos():
    """Parámetro de impacto o masa no positivos lanzan ValueError."""
    with pytest.raises(ValueError):
        deflexion_rg_rad(0)
    with pytest.raises(ValueError):
        deflexion_rg_rad(-1e8)
    with pytest.raises(ValueError):
        deflexion_newton_rad(0)
    with pytest.raises(ValueError):
        deflexion_rg_rad(1e8, masa_kg=0)
    with pytest.raises(ValueError):
        desviacion_entre_medida_y_prediccion(1.98, 0)


def test_resumen_casos_coherente():
    """El resumen del vídeo es coherente con las funciones de física."""
    r = resumen_casos()
    limbo = deflexion_limbo_solar_arcsec()
    assert r["rg_arcsec"] == pytest.approx(limbo["rg_arcsec"])
    assert r["newton_arcsec"] == pytest.approx(limbo["newton_arcsec"])
    assert r["sobral_arcsec"] == SOBRAL_ARCSEC
    assert r["principe_arcsec"] == PRINCIPE_ARCSEC
    assert r["fecha_eclipse"] == "29 de mayo de 1919"
    assert math.isclose(r["cociente_rg_newton"], 2.0, abs_tol=0.001)
