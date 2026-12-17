import pytest

from src.compilador import executar
from src.erros import ErroExecucao


def test_interpreta_variaveis_condicional_e_laco():
    codigo = """
    int total = 0;
    for (int i = 1; i <= 4; i = i + 1) {
        total = total + i;
    }
    if (total == 10) {
        int temporaria = 99;
    }
    """

    resultado = executar(codigo)

    assert resultado.variaveis == {"total": 10}


def test_comandos_nativos_coletam_efeitos_e_chamam_callbacks():
    tarefas = []
    registros = []
    codigo = '''
    int numero = 7;
    registrar("valor: " + texto(numero));
    executar("tarefa_" + texto(numero));
    '''

    resultado = executar(codigo, tarefas.append, registros.append)

    assert resultado.tarefas == ["tarefa_7"]
    assert resultado.registros == ["valor: 7"]
    assert tarefas == ["tarefa_7"]
    assert registros == ["valor: 7"]


def test_promove_int_para_float_e_divisao_inteira():
    codigo = "int metade = 7 / 2; float medida = 3; medida = medida / 2;"

    resultado = executar(codigo)

    assert resultado.variaveis == {"metade": 3, "medida": 1.5}


@pytest.mark.parametrize("expressao", ["10 / 0", "10 % 0"])
def test_divisao_ou_modulo_por_zero_gera_erro_de_execucao(expressao):
    with pytest.raises(ErroExecucao):
        executar(f"int valor = {expressao};")


def test_laco_sem_fim_tem_limite_de_seguranca():
    with pytest.raises(ErroExecucao, match="limite"):
        executar("for (;;) {}", limite_iteracoes=3)
