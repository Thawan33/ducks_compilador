"""Tabela de símbolos com pilha de escopos."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Simbolo:
    nome: str
    tipo: str        # "int" | "float" | "string"
    linha: int       # linha da declaração


class TabelaSimbolos:
    def __init__(self):
        self._escopos: list[dict[str, Simbolo]] = [{}]   # escopo global

    def abrir_escopo(self) -> None:
        self._escopos.append({})

    def fechar_escopo(self) -> None:
        self._escopos.pop()

    def declarar(self, simbolo: Simbolo) -> Simbolo | None:
        """Declara no escopo atual. Devolve o símbolo anterior se já existir neste escopo."""
        atual = self._escopos[-1]
        if simbolo.nome in atual:
            return atual[simbolo.nome]
        atual[simbolo.nome] = simbolo
        return None

    def buscar(self, nome: str) -> Simbolo | None:
        """Procura do escopo mais interno para o mais externo."""
        for escopo in reversed(self._escopos):
            if nome in escopo:
                return escopo[nome]
        return None
