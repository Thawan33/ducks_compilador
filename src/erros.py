"""Erros reportados pelo compilador Ducks, um tipo por fase."""


class ErroCompilacao(Exception):
    fase = "Erro"

    def __init__(self, linha: int, mensagem: str, coluna: int | None = None):
        self.linha = linha
        self.coluna = coluna
        self.mensagem = mensagem
        local = f"linha {linha}" + (f", coluna {coluna}" if coluna is not None else "")
        super().__init__(f"{self.fase} [{local}]: {mensagem}")


class ErroLexico(ErroCompilacao):
    fase = "Erro léxico"


class ErroSintatico(ErroCompilacao):
    fase = "Erro sintático"


class ErroSemantico(ErroCompilacao):
    fase = "Erro semântico"


class ErroExecucao(ErroCompilacao):
    fase = "Erro de execução"


class FalhaCompilacao(Exception):
    """Agrupa os erros encontrados; a compilação para na primeira fase que falhar."""

    def __init__(self, erros: list[ErroCompilacao]):
        self.erros = erros
        super().__init__("\n".join(str(e) for e in erros))
