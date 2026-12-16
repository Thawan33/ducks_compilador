"""Converte a árvore sintática do ANTLR (parse tree) na AST da Ducks."""
from __future__ import annotations

from src.gerado.DucksParser import DucksParser
from src.gerado.DucksVisitor import DucksVisitor
from src import ast_nos as ast


def _linha(ctx) -> int:
    return ctx.start.line


def _decodificar_string(bruto: str) -> str:
    """Remove as aspas e trata os escapes \\n, \\t, \\" e \\\\."""
    conteudo = bruto[1:-1]
    escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
    resultado, i = [], 0
    while i < len(conteudo):
        c = conteudo[i]
        if c == "\\" and i + 1 < len(conteudo):
            resultado.append(escapes[conteudo[i + 1]])
            i += 2
        else:
            resultado.append(c)
            i += 1
    return "".join(resultado)


class ConstrutorAST(DucksVisitor):

    # ----------------------------- Programa -----------------------------

    def visitPrograma(self, ctx: DucksParser.ProgramaContext):
        return ast.Programa(_linha(ctx), [self.visit(i) for i in ctx.instrucao()])

    def visitInstrucao(self, ctx: DucksParser.InstrucaoContext):
        # Cada alternativa tem exatamente um filho relevante (o ';' é ignorado)
        return self.visit(ctx.getChild(0))

    def visitBloco(self, ctx: DucksParser.BlocoContext):
        return ast.Bloco(_linha(ctx), [self.visit(i) for i in ctx.instrucao()])

    # ----------------------------- Instruções ---------------------------

    def visitDeclaracao(self, ctx: DucksParser.DeclaracaoContext):
        valor = self.visit(ctx.expr()) if ctx.expr() else None
        return ast.Declaracao(_linha(ctx), ctx.tipo().getText(), ctx.ID().getText(), valor)

    def visitAtribuicao(self, ctx: DucksParser.AtribuicaoContext):
        return ast.Atribuicao(_linha(ctx), ctx.ID().getText(), self.visit(ctx.expr()))

    def visitCmdExecutar(self, ctx: DucksParser.CmdExecutarContext):
        return ast.Executar(_linha(ctx), self.visit(ctx.expr()))

    def visitCmdRegistrar(self, ctx: DucksParser.CmdRegistrarContext):
        return ast.Registrar(_linha(ctx), self.visit(ctx.expr()))

    def visitCondicional(self, ctx: DucksParser.CondicionalContext):
        senao = None
        if ctx.ELSE():
            senao = self.visit(ctx.bloco(1) if len(ctx.bloco()) > 1 else ctx.condicional())
        return ast.If(_linha(ctx), self.visit(ctx.expr()), self.visit(ctx.bloco(0)), senao)

    def visitRepeticao(self, ctx: DucksParser.RepeticaoContext):
        return ast.For(
            _linha(ctx),
            self.visit(ctx.inicio) if ctx.inicio else None,
            self.visit(ctx.condicao) if ctx.condicao else None,
            self.visit(ctx.passo) if ctx.passo else None,
            self.visit(ctx.bloco()),
        )

    def visitForInicio(self, ctx: DucksParser.ForInicioContext):
        return self.visit(ctx.getChild(0))

    # ----------------------------- Expressões ---------------------------

    def visitExprParenteses(self, ctx):
        return self.visit(ctx.expr())

    def visitExprNegativo(self, ctx):
        return ast.Negativo(_linha(ctx), self.visit(ctx.expr()))

    def _binaria(self, ctx):
        return ast.Binaria(_linha(ctx), ctx.op.text, self.visit(ctx.esquerda), self.visit(ctx.direita))

    visitExprMultiplicativa = _binaria
    visitExprAditiva = _binaria
    visitExprRelacional = _binaria
    visitExprIgualdade = _binaria

    def visitExprTexto(self, ctx):
        return ast.Texto(_linha(ctx), self.visit(ctx.expr()))

    def visitExprInt(self, ctx):
        return ast.LiteralInt(_linha(ctx), int(ctx.getText()))

    def visitExprFloat(self, ctx):
        return ast.LiteralFloat(_linha(ctx), float(ctx.getText()))

    def visitExprString(self, ctx):
        return ast.LiteralString(_linha(ctx), _decodificar_string(ctx.getText()))

    def visitExprVariavel(self, ctx):
        return ast.Variavel(_linha(ctx), ctx.getText())
