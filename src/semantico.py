"""Análise semântica: escopo, variáveis não declaradas e checagem de tipos.

Regras de tipo da Ducks:
  - int pode ser usado onde se espera float (promoção automática); o contrário é erro.
  - + - * /  entre números: int com int dá int; se um lado for float, dá float.
  - %        só entre int.
  - +        entre string e string concatena. string com número é erro (use texto(x)).
  - < > <= >= só entre números; == e != entre números ou entre strings.
  - Comparações produzem o tipo interno "bool", aceito apenas como condição de if/for.
  - executar(...) e registrar(...) exigem string.
"""
from __future__ import annotations

from src import ast_nos as ast
from src.erros import ErroSemantico
from src.tabela_simbolos import Simbolo, TabelaSimbolos

NUMERICOS = {"int", "float"}
BOOL = "bool"


def _compativel(destino: str, origem: str) -> bool:
    return destino == origem or (destino == "float" and origem == "int")


class AnalisadorSemantico:
    def __init__(self):
        self.tabela = TabelaSimbolos()
        self.erros: list[ErroSemantico] = []

    def analisar(self, programa: ast.Programa) -> list[ErroSemantico]:
        for instrucao in programa.instrucoes:
            self._instrucao(instrucao)
        return self.erros

    def _erro(self, no: ast.No, mensagem: str) -> None:
        self.erros.append(ErroSemantico(no.linha, mensagem))

    # ------------------------------ Instruções ------------------------------

    def _instrucao(self, no: ast.Instrucao) -> None:
        metodo = getattr(self, f"_inst_{type(no).__name__}")
        metodo(no)

    def _inst_Declaracao(self, no: ast.Declaracao) -> None:
        if no.valor is not None:
            tipo_valor = self._expr(no.valor)
            if tipo_valor and not _compativel(no.tipo, tipo_valor):
                self._erro(no, f"não é possível inicializar '{no.nome}' ({no.tipo}) com valor do tipo {tipo_valor}")
        anterior = self.tabela.declarar(Simbolo(no.nome, no.tipo, no.linha))
        if anterior:
            self._erro(no, f"variável '{no.nome}' já foi declarada neste escopo (linha {anterior.linha})")

    def _inst_Atribuicao(self, no: ast.Atribuicao) -> None:
        tipo_valor = self._expr(no.valor)
        simbolo = self.tabela.buscar(no.nome)
        if simbolo is None:
            self._erro(no, f"variável '{no.nome}' não foi declarada")
        elif tipo_valor and not _compativel(simbolo.tipo, tipo_valor):
            self._erro(no, f"não é possível atribuir valor do tipo {tipo_valor} a '{no.nome}' ({simbolo.tipo})")

    def _inst_Bloco(self, no: ast.Bloco) -> None:
        self.tabela.abrir_escopo()
        for instrucao in no.instrucoes:
            self._instrucao(instrucao)
        self.tabela.fechar_escopo()

    def _inst_If(self, no: ast.If) -> None:
        self._exigir_condicao(no.condicao, "if")
        self._instrucao(no.entao)
        if no.senao is not None:
            self._instrucao(no.senao)

    def _inst_For(self, no: ast.For) -> None:
        self.tabela.abrir_escopo()          # escopo da variável de controle
        if no.inicio is not None:
            self._instrucao(no.inicio)
        if no.condicao is not None:
            self._exigir_condicao(no.condicao, "for")
        if no.passo is not None:
            self._instrucao(no.passo)
        self._instrucao(no.corpo)
        self.tabela.fechar_escopo()

    def _inst_Executar(self, no: ast.Executar) -> None:
        self._exigir_string(no.tarefa, "executar")

    def _inst_Registrar(self, no: ast.Registrar) -> None:
        self._exigir_string(no.mensagem, "registrar")

    def _exigir_condicao(self, expr: ast.Expr, comando: str) -> None:
        tipo = self._expr(expr)
        if tipo and tipo != BOOL:
            self._erro(expr, f"a condição do {comando} deve ser uma comparação, mas é do tipo {tipo}")

    def _exigir_string(self, expr: ast.Expr, comando: str) -> None:
        tipo = self._expr(expr)
        if tipo and tipo != "string":
            dica = " (use texto(...) para converter)" if tipo in NUMERICOS else ""
            self._erro(expr, f"{comando}(...) espera string, mas recebeu {tipo}{dica}")

    # ------------------------------ Expressões ------------------------------
    # Devolvem o tipo da expressão, ou None se já houve erro nela
    # (evita uma cascata de mensagens para o mesmo problema).

    def _expr(self, no: ast.Expr) -> str | None:
        return getattr(self, f"_expr_{type(no).__name__}")(no)

    def _expr_LiteralInt(self, no):
        return "int"

    def _expr_LiteralFloat(self, no):
        return "float"

    def _expr_LiteralString(self, no):
        return "string"

    def _expr_Variavel(self, no: ast.Variavel):
        simbolo = self.tabela.buscar(no.nome)
        if simbolo is None:
            self._erro(no, f"variável '{no.nome}' não foi declarada")
            return None
        return simbolo.tipo

    def _expr_Negativo(self, no: ast.Negativo):
        tipo = self._expr(no.operando)
        if tipo and tipo not in NUMERICOS:
            self._erro(no, f"operador '-' unário não se aplica ao tipo {tipo}")
            return None
        return tipo

    def _expr_Texto(self, no: ast.Texto):
        tipo = self._expr(no.expr)
        if tipo == BOOL:
            self._erro(no, "texto(...) não aceita o resultado de uma comparação")
            return None
        return "string" if tipo else None

    def _expr_Binaria(self, no: ast.Binaria):
        esq, dir_ = self._expr(no.esq), self._expr(no.dir)
        if esq is None or dir_ is None:
            return None
        op = no.op

        if op == "+" and esq == dir_ == "string":
            return "string"
        if op in {"+", "-", "*", "/"} and esq in NUMERICOS and dir_ in NUMERICOS:
            return "float" if "float" in (esq, dir_) else "int"
        if op == "%" and esq == dir_ == "int":
            return "int"
        if op in {"<", ">", "<=", ">="} and esq in NUMERICOS and dir_ in NUMERICOS:
            return BOOL
        if op in {"==", "!="} and (
            (esq in NUMERICOS and dir_ in NUMERICOS) or esq == dir_ == "string"
        ):
            return BOOL

        dica = ""
        if op == "+" and "string" in (esq, dir_) and ({esq, dir_} & NUMERICOS):
            dica = " (use texto(...) para converter o número)"
        self._erro(no, f"operação inválida: {esq} {op} {dir_}{dica}")
        return None
