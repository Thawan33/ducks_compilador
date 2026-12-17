"""Interpretador da AST da linguagem Ducks."""
from __future__ import annotations

from typing import Callable

from src import ast_nos as ast
from src.erros import ErroExecucao


class Interpretador:
    """Executa uma AST já validada e mantém os efeitos dos comandos nativos.

    `executar` chama o callback de mesmo nome, se fornecido. Sem callback,
    tarefas são guardadas em `tarefas`; mensagens de `registrar` são guardadas
    em `registros` e também enviadas ao callback opcional.
    """

    def __init__(
        self,
        ao_executar: Callable[[str], None] | None = None,
        ao_registrar: Callable[[str], None] | None = None,
        limite_iteracoes: int = 100_000,
    ):
        self._escopos: list[dict[str, object]] = [{}]
        self.ao_executar = ao_executar
        self.ao_registrar = ao_registrar
        self.limite_iteracoes = limite_iteracoes
        self.tarefas: list[str] = []
        self.registros: list[str] = []
        self.variaveis: dict[str, object] = {}

    def executar(self, programa: ast.Programa) -> dict[str, object]:
        for instrucao in programa.instrucoes:
            self._instrucao(instrucao)
        self.variaveis = dict(self._escopos[0])
        return dict(self.variaveis)

    def _erro(self, no: ast.No, mensagem: str):
        raise ErroExecucao(no.linha, mensagem)

    def _abrir_escopo(self):
        self._escopos.append({})

    def _fechar_escopo(self):
        self._escopos.pop()

    def _buscar(self, nome: str, no: ast.No):
        for escopo in reversed(self._escopos):
            if nome in escopo:
                return escopo[nome]
        self._erro(no, f"variável '{nome}' não está disponível durante a execução")

    def _instrucao(self, no: ast.Instrucao):
        getattr(self, f"_inst_{type(no).__name__}")(no)

    def _inst_Declaracao(self, no: ast.Declaracao):
        atual = self._escopos[-1]
        if no.nome in atual:
            self._erro(no, f"variável '{no.nome}' já foi declarada neste escopo")
        if no.valor is None:
            valor = {"int": 0, "float": 0.0, "string": ""}[no.tipo]
        else:
            valor = self._expr(no.valor)
            if no.tipo == "float" and type(valor) is int:
                valor = float(valor)
        atual[no.nome] = valor

    def _inst_Atribuicao(self, no: ast.Atribuicao):
        valor = self._expr(no.valor)
        for escopo in reversed(self._escopos):
            if no.nome in escopo:
                if type(escopo[no.nome]) is float and type(valor) is int:
                    valor = float(valor)
                escopo[no.nome] = valor
                return
        self._erro(no, f"variável '{no.nome}' não está disponível durante a execução")

    def _inst_Bloco(self, no: ast.Bloco):
        self._abrir_escopo()
        try:
            for instrucao in no.instrucoes:
                self._instrucao(instrucao)
        finally:
            self._fechar_escopo()

    def _inst_If(self, no: ast.If):
        if self._expr(no.condicao):
            self._instrucao(no.entao)
        elif no.senao is not None:
            self._instrucao(no.senao)

    def _inst_For(self, no: ast.For):
        self._abrir_escopo()
        try:
            if no.inicio is not None:
                self._instrucao(no.inicio)
            iteracoes = 0
            while no.condicao is None or self._expr(no.condicao):
                if iteracoes >= self.limite_iteracoes:
                    self._erro(no, f"laço excedeu o limite de {self.limite_iteracoes} iterações")
                self._instrucao(no.corpo)
                if no.passo is not None:
                    self._instrucao(no.passo)
                iteracoes += 1
        finally:
            self._fechar_escopo()

    def _inst_Executar(self, no: ast.Executar):
        tarefa = self._expr(no.tarefa)
        self.tarefas.append(tarefa)
        if self.ao_executar is not None:
            self.ao_executar(tarefa)

    def _inst_Registrar(self, no: ast.Registrar):
        mensagem = self._expr(no.mensagem)
        self.registros.append(mensagem)
        if self.ao_registrar is None:
            print(mensagem)
        else:
            self.ao_registrar(mensagem)

    def _expr(self, no: ast.Expr):
        return getattr(self, f"_expr_{type(no).__name__}")(no)

    def _expr_LiteralInt(self, no: ast.LiteralInt):
        return no.valor

    def _expr_LiteralFloat(self, no: ast.LiteralFloat):
        return no.valor

    def _expr_LiteralString(self, no: ast.LiteralString):
        return no.valor

    def _expr_Variavel(self, no: ast.Variavel):
        return self._buscar(no.nome, no)

    def _expr_Negativo(self, no: ast.Negativo):
        return -self._expr(no.operando)

    def _expr_Texto(self, no: ast.Texto):
        valor = self._expr(no.expr)
        if isinstance(valor, float):
            return format(valor, ".15g")
        return str(valor)

    def _expr_Binaria(self, no: ast.Binaria):
        esq = self._expr(no.esq)
        dir_ = self._expr(no.dir)
        op = no.op
        if op in {"+", "-", "*", "/"} and (
            type(esq) is float or type(dir_) is float
        ):
            esq, dir_ = float(esq), float(dir_)
        if op == "+":
            return esq + dir_
        if op == "-":
            return esq - dir_
        if op == "*":
            return esq * dir_
        if op == "/":
            if dir_ == 0:
                self._erro(no, "divisão por zero")
            return esq / dir_
        if op == "/":
            if dir_ == 0:
                self._erro(no, "divisão por zero")
            if type(esq) is int and type(dir_) is int:
                return esq // dir_
            return esq / dir_
        if op == "<":
            return esq < dir_
        if op == ">":
            return esq > dir_
        if op == "<=":
            return esq <= dir_
        if op == ">=":
            return esq >= dir_
        if op == "==":
            return esq == dir_
        if op == "!=":
            return esq != dir_
        self._erro(no, f"operador desconhecido '{op}'")


def interpretar(
    programa: ast.Programa,
    ao_executar: Callable[[str], None] | None = None,
    ao_registrar: Callable[[str], None] | None = None,
    limite_iteracoes: int = 100_000,
) -> Interpretador:
    """Executa uma AST e devolve o interpretador com variáveis e efeitos coletados."""
    interpretador = Interpretador(ao_executar, ao_registrar, limite_iteracoes)
    interpretador.executar(programa)
    return interpretador
