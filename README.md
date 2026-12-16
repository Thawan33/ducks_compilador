# Ducks — compilador para uma DSL de automação

Ducks é uma linguagem de domínio específico para descrever rotinas simples de automação. O projeto implementa análise léxica e sintática, construção de uma árvore sintática abstrata (AST), análise semântica e interpretação da AST. `compilar(codigo)` valida o programa e devolve sua AST. `executar(codigo)` compila e interpreta o código.

## Requisitos

- Python 3.10 ou superior
- `pip`

## Instalação e testes

No terminal, na pasta raiz do projeto:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux ou macOS
source .venv/bin/activate
```

Instale as dependências e execute os testes:

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

Os testes usam os exemplos em `tests/validos/` e `tests/invalidos/`, além de verificar o comportamento do interpretador. Para compilar um texto em Python, importe `compilar` de `src.compilador`; ela recebe o código como string e devolve a AST ou levanta `FalhaCompilacao` com os erros encontrados. Para executar, use `executar`; os erros de execução são reportados como `ErroExecucao`.

## Como o compilador foi feito

- **Gramática e lexer/parser:** `grammar/Ducks.g4` define as regras da linguagem. Os arquivos gerados pelo ANTLR para Python ficam em `src/gerado/`.
- **Análise léxica:** reconhece tokens, ignora espaços e comentários `//` e `/* ... */` e aponta caracteres inválidos e strings sem aspas de fechamento, com linha e coluna.
- **Análise sintática:** o parser ANTLR valida a estrutura do programa e reporta erros de sintaxe.
- **AST:** `src/construtor_ast.py` converte a árvore do parser em nós definidos em `src/ast_nos.py`.
- **Análise semântica:** `src/semantico.py` usa a tabela de símbolos de `src/tabela_simbolos.py` para verificar declarações, escopos, atribuições e tipos.
- **Backend:** `src/interpretador.py` percorre a AST, avalia expressões e executa instruções, blocos, condicionais e laços.

## Executar um programa

Use `executar` a partir de Python. `registrar(...)` imprime a mensagem no terminal por padrão. `executar(...)` guarda a tarefa em `tarefas`; a aplicação chamadora pode fornecer um callback para conectá-la ao serviço de automação desejado.

```python
from pathlib import Path
from src.compilador import executar

codigo = Path("tests/validos/04_completo.ducks").read_text(encoding="utf-8")
resultado = executar(codigo, ao_executar=lambda tarefa: print(f"Tarefa: {tarefa}"))

print("Tarefas solicitadas:", resultado.tarefas)
print("Mensagens registradas:", resultado.registros)
print("Variáveis globais:", resultado.variaveis)
```

O retorno é o objeto interpretador. Ele expõe as tarefas solicitadas em `tarefas`, mensagens em `registros` e o estado final do escopo global em `variaveis`. Um `for` sem condição tem limite padrão de 100.000 iterações; o limite pode ser ajustado com `limite_iteracoes`.

## Gramática e recursos

Em linhas gerais, um programa é uma sequência de declarações, atribuições, comandos nativos, condicionais, laços e blocos:

```text
programa     ::= instrucao*
instrucao    ::= declaracao ';' | atribuicao ';' | comando ';'
               | condicional | repeticao | bloco
declaracao   ::= tipo ID ('=' expr)?
tipo         ::= 'int' | 'float' | 'string'
atribuicao   ::= ID '=' expr
comando      ::= 'executar' '(' expr ')' | 'registrar' '(' expr ')'
condicional  ::= 'if' '(' expr ')' bloco ('else' (bloco | condicional))?
repeticao    ::= 'for' '(' inicio? ';' condicao? ';' passo? ')' bloco
bloco        ::= '{' instrucao* '}'
```

Expressões incluem literais inteiros, decimais e strings, variáveis, parênteses, negação numérica, aritmética (`+`, `-`, `*`, `/`, `%`) e comparações (`<`, `>`, `<=`, `>=`, `==`, `!=`). `texto(expr)` converte um valor numérico em string.

`executar(string)` representa uma tarefa de automação e `registrar(string)` uma mensagem de log. Durante a interpretação, as tarefas são coletadas e podem ser enviadas a um callback; mensagens são impressas e coletadas, ou encaminhadas a um callback fornecido.

Regras semânticas principais: `int` pode ser promovido para `float`; não há conversão implícita de `float` para `int`; strings podem ser concatenadas entre si; não se somam strings e números diretamente. Condições de `if` e `for` devem ser comparações. Variáveis precisam ser declaradas antes do uso, não podem ser redeclaradas no mesmo escopo, e declarações dentro de blocos seguem escopo local.

## Exemplo

```ducks
string ambiente = "producao";
int tentativas = 3;

registrar("Iniciando deploy em " + ambiente);
for (int i = 0; i < tentativas; i = i + 1) {
    executar("deploy_" + ambiente);
}
```

Veja exemplos adicionais em `tests/validos/`. Os programas inválidos em `tests/invalidos/` cobrem erros léxicos, sintáticos e semânticos.

## Regenerar os arquivos ANTLR

O runtime Python do ANTLR está fixado em `requirements.txt`. Se alterar `grammar/Ducks.g4`, regenere o lexer, parser e visitor para Python a partir da raiz do projeto:

```bash
java -jar caminho/para/antlr-4.13.2-complete.jar \
  -Dlanguage=Python3 -visitor -no-listener \
  -o src/gerado grammar/Ducks.g4
```

O ANTLR exige Java instalado. Após regenerar, execute os testes para confirmar que o código gerado continua compatível.

## Estrutura do projeto

```text
grammar/Ducks.g4          Gramática da linguagem
src/compilador.py         Pipeline das fases de análise
src/construtor_ast.py     Conversão do parser para a AST
src/ast_nos.py            Definição dos nós da AST
src/semantico.py          Verificações semânticas e de tipos
src/tabela_simbolos.py    Símbolos e pilha de escopos
src/gerado/               Lexer, parser e visitor ANTLR gerados
tests/validos/            Programas válidos de exemplo
tests/invalidos/          Casos de erro por fase
tests/test_compilador.py  Testes automatizados
```
