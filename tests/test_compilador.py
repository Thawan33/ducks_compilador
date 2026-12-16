"""Roda todos os programas de tests/validos e tests/invalidos.

Uso: python -m pytest -v
"""
from pathlib import Path

import pytest

from src.compilador import compilar
from src.erros import ErroLexico, ErroSemantico, ErroSintatico, FalhaCompilacao

PASTA = Path(__file__).parent
VALIDOS = sorted((PASTA / "validos").glob("*.ducks"))
INVALIDOS = sorted((PASTA / "invalidos").glob("*.ducks"))

FASE_POR_PREFIXO = {
    "erro_lexico": ErroLexico,
    "erro_sintatico": ErroSintatico,
    "erro_semantico": ErroSemantico,
}


def _ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8")


@pytest.mark.parametrize("arquivo", VALIDOS, ids=lambda p: p.name)
def test_programa_valido_compila(arquivo):
    compilar(_ler(arquivo))


@pytest.mark.parametrize("arquivo", INVALIDOS, ids=lambda p: p.name)
def test_programa_invalido_falha_na_fase_certa(arquivo):
    fase = next(cls for prefixo, cls in FASE_POR_PREFIXO.items() if arquivo.name.startswith(prefixo))
    with pytest.raises(FalhaCompilacao) as falha:
        compilar(_ler(arquivo))
    assert all(isinstance(e, fase) for e in falha.value.erros), str(falha.value)
