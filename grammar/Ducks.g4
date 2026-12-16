// Gramática da DSL Ducks (.ducks): automação de tarefas.
// Gerar o parser: antlr4 -Dlanguage=Python3 -visitor -no-listener Ducks.g4
grammar Ducks;

// ============================ SINTÁTICO ============================

programa
    : instrucao* EOF
    ;

instrucao
    : declaracao ';'
    | atribuicao ';'
    | comandoNativo ';'
    | condicional
    | repeticao
    | bloco
    ;

bloco
    : '{' instrucao* '}'
    ;

// int x = 1;   float y;   string s = "a";
declaracao
    : tipo ID ('=' expr)?
    ;

tipo
    : INT | FLOAT | STRING
    ;

atribuicao
    : ID '=' expr
    ;

// Comandos exclusivos do domínio de automação
comandoNativo
    : EXECUTAR  '(' expr ')'     # cmdExecutar
    | REGISTRAR '(' expr ')'     # cmdRegistrar
    ;

condicional
    : IF '(' expr ')' bloco (ELSE (bloco | condicional))?
    ;

// for (int i = 0; i < n; i = i + 1) { ... }
repeticao
    : FOR '(' inicio=forInicio? ';' condicao=expr? ';' passo=atribuicao? ')' bloco
    ;

forInicio
    : declaracao
    | atribuicao
    ;

// Precedência: da mais forte (topo) para a mais fraca (base)
expr
    : '(' expr ')'                                   # exprParenteses
    | op='-' expr                                    # exprNegativo
    | esquerda=expr op=('*' | '/' | '%') direita=expr         # exprMultiplicativa
    | esquerda=expr op=('+' | '-') direita=expr               # exprAditiva
    | esquerda=expr op=('<' | '>' | '<=' | '>=') direita=expr # exprRelacional
    | esquerda=expr op=('==' | '!=') direita=expr             # exprIgualdade
    | TEXTO '(' expr ')'                             # exprTexto
    | INT_LIT                                        # exprInt
    | FLOAT_LIT                                      # exprFloat
    | STRING_LIT                                     # exprString
    | ID                                             # exprVariavel
    ;

// ============================== LÉXICO ==============================

// Palavras-chave (antes de ID para terem prioridade)
INT       : 'int' ;
FLOAT     : 'float' ;
STRING    : 'string' ;
IF        : 'if' ;
ELSE      : 'else' ;
FOR       : 'for' ;
EXECUTAR  : 'executar' ;
REGISTRAR : 'registrar' ;
TEXTO     : 'texto' ;

FLOAT_LIT  : [0-9]+ '.' [0-9]+ ;
INT_LIT    : [0-9]+ ;
STRING_LIT : '"' ( '\\' [\\"nt] | ~["\\\r\n] )* '"' ;
// String sem aspas de fechamento até o fim da linha: vira erro léxico.
// Uma string fechada sempre é 1 caractere maior, então STRING_LIT tem prioridade.
STRING_ABERTA : '"' ( '\\' [\\"nt] | ~["\\\r\n] )* ;
ID         : [a-zA-Z_] [a-zA-Z_0-9]* ;

COMENTARIO_LINHA  : '//' ~[\r\n]* -> skip ;
COMENTARIO_BLOCO  : '/*' .*? '*/' -> skip ;
ESPACO            : [ \t\r\n]+ -> skip ;

// Qualquer outro caractere é erro léxico.
// Precisa ser a última regra.
CARACTERE_INVALIDO : . ;
