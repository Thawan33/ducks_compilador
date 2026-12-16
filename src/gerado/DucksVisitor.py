# Generated from Ducks.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .DucksParser import DucksParser
else:
    from DucksParser import DucksParser

# This class defines a complete generic visitor for a parse tree produced by DucksParser.

class DucksVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by DucksParser#programa.
    def visitPrograma(self, ctx:DucksParser.ProgramaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#instrucao.
    def visitInstrucao(self, ctx:DucksParser.InstrucaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#bloco.
    def visitBloco(self, ctx:DucksParser.BlocoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#declaracao.
    def visitDeclaracao(self, ctx:DucksParser.DeclaracaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#tipo.
    def visitTipo(self, ctx:DucksParser.TipoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#atribuicao.
    def visitAtribuicao(self, ctx:DucksParser.AtribuicaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#cmdExecutar.
    def visitCmdExecutar(self, ctx:DucksParser.CmdExecutarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#cmdRegistrar.
    def visitCmdRegistrar(self, ctx:DucksParser.CmdRegistrarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#condicional.
    def visitCondicional(self, ctx:DucksParser.CondicionalContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#repeticao.
    def visitRepeticao(self, ctx:DucksParser.RepeticaoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#forInicio.
    def visitForInicio(self, ctx:DucksParser.ForInicioContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprInt.
    def visitExprInt(self, ctx:DucksParser.ExprIntContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprNegativo.
    def visitExprNegativo(self, ctx:DucksParser.ExprNegativoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprTexto.
    def visitExprTexto(self, ctx:DucksParser.ExprTextoContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprParenteses.
    def visitExprParenteses(self, ctx:DucksParser.ExprParentesesContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprAditiva.
    def visitExprAditiva(self, ctx:DucksParser.ExprAditivaContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprRelacional.
    def visitExprRelacional(self, ctx:DucksParser.ExprRelacionalContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprString.
    def visitExprString(self, ctx:DucksParser.ExprStringContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprVariavel.
    def visitExprVariavel(self, ctx:DucksParser.ExprVariavelContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprFloat.
    def visitExprFloat(self, ctx:DucksParser.ExprFloatContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprIgualdade.
    def visitExprIgualdade(self, ctx:DucksParser.ExprIgualdadeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by DucksParser#exprMultiplicativa.
    def visitExprMultiplicativa(self, ctx:DucksParser.ExprMultiplicativaContext):
        return self.visitChildren(ctx)



del DucksParser