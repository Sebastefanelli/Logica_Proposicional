import re
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple, Optional

class TokenType(Enum):
    # Operadores lógicos
    NOT = "NOT"           # -
    AND = "AND"           # ^
    OR = "OR"             # v
    IMPLIES = "IMPLIES"   # ->
    BICONDITIONAL = "BICONDITIONAL"  # <->
    
    # Paréntesis
    LPAREN = "LPAREN"     # (
    RPAREN = "RPAREN"     # )
    
    # Variables proposicionales
    VARIABLE = "VARIABLE" # p, q, r, s, etc.
    
    # Constantes lógicas
    TRUE = "TRUE"         # T (tautología)
    FALSE = "FALSE"       # C (contradicción)
    
    # Fin de entrada
    EOF = "EOF"

@dataclass
class Token:
    type: TokenType
    value: str
    position: int

class LogicLexer:
    def __init__(self, text: str):
        self.text = text.replace(' ', '').replace('\n', '').replace('\t', '')
        self.position = 0
        self.current_char = self.text[0] if self.text else None
    
    def error(self, message: str = "Caracter inválido"):
        raise ValueError(f"Error léxico en posición {self.position}: {message}")
    
    def advance(self):
        """Avanza al siguiente caracter"""
        self.position += 1
        if self.position >= len(self.text):
            self.current_char = None
        else:
            self.current_char = self.text[self.position]
    
    def peek(self, offset: int = 1) -> Optional[str]:
        """Mira el caracter siguiente sin avanzar"""
        peek_pos = self.position + offset
        if peek_pos >= len(self.text):
            return None
        return self.text[peek_pos]
    
    def skip_whitespace(self):
        """Salta espacios en blanco (aunque ya los eliminamos)"""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()
    
    def read_variable(self) -> str:
        """Lee una variable proposicional (una letra seguida opcionalmente por dígitos)"""
        result = ''
        # Debe empezar con una letra
        if self.current_char and self.current_char.isalpha():
            result += self.current_char
            self.advance()
            # Puede seguir con dígitos
            while self.current_char is not None and self.current_char.isdigit():
                result += self.current_char
                self.advance()
        return result
    
    def get_next_token(self) -> Token:
        """Obtiene el siguiente token"""
        while self.current_char is not None:
            pos = self.position
            
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            
            # Bicondicional (debe ir antes que implicación)
            if self.current_char == '<' and self.peek() == '-' and self.peek(2) == '>':
                self.advance()  # <
                self.advance()  # -
                self.advance()  # >
                return Token(TokenType.BICONDITIONAL, '<->', pos)
            
            # Implicación (debe ir antes de negación)
            if self.current_char == '-' and self.peek() == '>':
                self.advance()  # -
                self.advance()  # >
                return Token(TokenType.IMPLIES, '->', pos)
            
            # Negación
            if self.current_char == '-':
                self.advance()
                return Token(TokenType.NOT, '-', pos)
            
            # Conjunción
            if self.current_char == '^':
                self.advance()
                return Token(TokenType.AND, '^', pos)
            
            # Disyunción
            if self.current_char == 'v':
                self.advance()
                return Token(TokenType.OR, 'v', pos)
            
            # Paréntesis izquierdo
            if self.current_char == '(':
                self.advance()
                return Token(TokenType.LPAREN, '(', pos)
            
            # Paréntesis derecho
            if self.current_char == ')':
                self.advance()
                return Token(TokenType.RPAREN, ')', pos)
            
            # Variables proposicionales y constantes lógicas
            if self.current_char.isalpha():
                var_name = self.read_variable()
                # Verificar si es una constante lógica (case-sensitive)
                if var_name == 'T':
                    return Token(TokenType.TRUE, 'T', pos)
                elif var_name == 'C':
                    return Token(TokenType.FALSE, 'C', pos)
                else:
                    return Token(TokenType.VARIABLE, var_name, pos)
            
            # Caracter no reconocido
            self.error(f"Caracter no reconocido: '{self.current_char}'")
        
        return Token(TokenType.EOF, '', self.position)
    
    def tokenize(self) -> List[Token]:
        """Tokeniza toda la entrada"""
        tokens = []
        token = self.get_next_token()
        while token.type != TokenType.EOF:
            tokens.append(token)
            token = self.get_next_token()
        tokens.append(token)  # Agregar EOF
        return tokens

def test_lexer():
    """Pruebas del lexer"""
    test_cases = [
        "p",
        "-p",
        "p ^ q",
        "p v q",
        "p -> q",
        "p <-> q",
        "(p ^ q) -> r",
        "-p v (q ^ r)",
        "(-q v r) -> p"
    ]
    
    for test in test_cases:
        print(f"Entrada: {test}")
        lexer = LogicLexer(test)
        tokens = lexer.tokenize()
        for token in tokens:
            if token.type != TokenType.EOF:
                print(f"  {token.type.value}: '{token.value}'")
        print()

if __name__ == "__main__":
    test_lexer()
