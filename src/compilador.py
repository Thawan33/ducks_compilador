"""Pipeline de front-end: léxico -> sintático -> AST -> semântico."""
from __future__ import annotations

from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from src import ast_nos as ast
from src.construtor_ast import ConstrutorAST
from src.erros import ErroLexico, ErroSintatico, FalhaCompilacao
from src.interpretador import interpretar as _interpretar
from src.gerado.DucksLexer import DucksLexer
from src.gerado.DucksParser import DucksParser
from src.semantico import AnalisadorSemantico


class _ColetorErrosSintaticos(ErrorListener):
    def __init__(self):
        self.erros: list[ErroSintatico] = []

    def syntaxError(self, recognizer, simbolo, linha, coluna, mensagem, e):
        self.erros.append(ErroSintatico(linha, _traduzir(mensagem), coluna + 1))


def _traduzir(mensagem: str) -> str:
    """Traduz o início das mensagens padrão do ANTLR."""
    trocas = [
        ("mismatched input", "entrada inesperada"),
        ("extraneous input", "entrada sobrando"),
        ("no viable alternative at input", "construção inválida em"),
        ("missing", "faltando"),
        ("expecting", "esperado"),
        ("at", "em"),
        ("<EOF>", "fim do arquivo"),
    ]
    for de, para in trocas:
        mensagem = mensagem.replace(de + " ", para + " ", 1) if de != "<EOF>" else mensagem.replace(de, para)
    return mensagem


def analisar_lexico(codigo: str) -> CommonTokenStream:
    lexer = DucksLexer(InputStream(codigo))
    lexer.removeErrorListeners()
    tokens = CommonTokenStream(lexer)
    tokens.fill()
    erros = []
    for t in tokens.tokens:
        if t.type == DucksLexer.STRING_ABERTA:
            erros.append(ErroLexico(t.line, "string sem aspas de fechamento", t.column + 1))
        elif t.type == DucksLexer.CARACTERE_INVALIDO:
            erros.append(ErroLexico(t.line, f"caractere inválido '{t.text}'", t.column + 1))
    if erros:
        raise FalhaCompilacao(erros)
    return tokens


def analisar_sintatico(tokens: CommonTokenStream) -> DucksParser.ProgramaContext:
    parser = DucksParser(tokens)
    parser.removeErrorListeners()
    coletor = _ColetorErrosSintaticos()
    parser.addErrorListener(coletor)
    arvore = parser.programa()
    if coletor.erros:
        raise FalhaCompilacao(coletor.erros)
    return arvore


def compilar(codigo: str) -> ast.Programa:
    """Executa todas as fases de análise e devolve a AST validada.

    Lança FalhaCompilacao com os erros da primeira fase que falhar.
    """
    tokens = analisar_lexico(codigo)
    arvore = analisar_sintatico(tokens)
    programa = ConstrutorAST().visit(arvore)
    erros = AnalisadorSemantico().analisar(programa)
    if erros:
        raise FalhaCompilacao(erros)
    return programa


def executar(
    codigo: str,
    ao_executar=None,
    ao_registrar=None,
    limite_iteracoes: int = 100_000,
):
    """Compila e interpreta código Ducks, devolvendo o estado final.

    `registrar` imprime as mensagens por padrão. Callbacks opcionais podem
    conectar os comandos nativos a ações fornecidas pela aplicação chamadora.
    """
    programa = compilar(codigo)
    return _interpretar(programa, ao_executar, ao_registrar, limite_iteracoes)
