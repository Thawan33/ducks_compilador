"""Nós da Árvore Sintática Abstrata (AST) da linguagem Ducks.

Cada nó guarda a linha do código-fonte, usada nas mensagens de erro
da análise semântica e da execução.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class No:
    linha: int


# ----------------------------- Expressões -----------------------------

@dataclass
class Expr(No):
    pass


@dataclass
class LiteralInt(Expr):
    valor: int


@dataclass
class LiteralFloat(Expr):
    valor: float


@dataclass
class LiteralString(Expr):
    valor: str


@dataclass
class Variavel(Expr):
    nome: str


@dataclass
class Negativo(Expr):
    operando: Expr


@dataclass
class Binaria(Expr):
    op: str          # + - * / % < > <= >= == !=
    esq: Expr
    dir: Expr


@dataclass
class Texto(Expr):
    """Conversão explícita: texto(expr) -> string."""
    expr: Expr


# ----------------------------- Instruções -----------------------------

@dataclass
class Instrucao(No):
    pass


@dataclass
class Declaracao(Instrucao):
    tipo: str                    # "int" | "float" | "string"
    nome: str
    valor: Optional[Expr] = None


@dataclass
class Atribuicao(Instrucao):
    nome: str
    valor: Expr


@dataclass
class Bloco(Instrucao):
    instrucoes: list[Instrucao] = field(default_factory=list)


@dataclass
class If(Instrucao):
    condicao: Expr
    entao: Bloco
    senao: Optional[Instrucao] = None   # Bloco ou outro If (else if)


@dataclass
class For(Instrucao):
    inicio: Optional[Instrucao]          # Declaracao ou Atribuicao
    condicao: Optional[Expr]
    passo: Optional[Atribuicao]
    corpo: Bloco


@dataclass
class Executar(Instrucao):
    """Comando nativo: executa uma tarefa de automação."""
    tarefa: Expr


@dataclass
class Registrar(Instrucao):
    """Comando nativo: registra uma mensagem no log."""
    mensagem: Expr


@dataclass
class Programa(No):
    instrucoes: list[Instrucao] = field(default_factory=list)
