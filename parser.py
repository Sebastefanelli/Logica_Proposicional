"""
Parser para fórmulas de lógica proposicional
Construye árboles de sintaxis abstracta (AST)
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Set, Dict, Any
from lexer import LogicLexer, Token, TokenType

# Clases para el Árbol de Sintaxis Abstracta (AST)

class LogicNode(ABC):
    
    @abstractmethod
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        """Evalúa la fórmula bajo una asignación de verdad"""
        pass
    
    @abstractmethod
    def get_variables(self) -> Set[str]:
        """Obtiene todas las variables proposicionales en la fórmula"""
        pass
    
    @abstractmethod
    def __str__(self) -> str:
        """Representación en cadena de la fórmula"""
        pass
    
    @abstractmethod
    def to_pretty_string(self) -> str:
        """Representación bonita de la fórmula"""
        pass

@dataclass
class Variable(LogicNode):
    """Nodo para variables proposicionales"""
    name: str
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        if self.name not in assignment:
            raise ValueError(f"Variable '{self.name}' no tiene valor asignado")
        return assignment[self.name]
    
    def get_variables(self) -> Set[str]:
        return {self.name}
    
    def __str__(self) -> str:
        return self.name
    
    def to_pretty_string(self) -> str:
        return self.name

@dataclass
class TrueConstant(LogicNode):
    """Nodo para la constante verdadera (tautología)"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        return True
    
    def get_variables(self) -> Set[str]:
        return set()
    
    def __str__(self) -> str:
        return "T"
    
    def to_pretty_string(self) -> str:
        return "⊤"

@dataclass
class FalseConstant(LogicNode):
    """Nodo para la constante falsa (contradicción)"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        return False
    
    def get_variables(self) -> Set[str]:
        return set()
    
    def __str__(self) -> str:
        return "C"
    
    def to_pretty_string(self) -> str:
        return "⊥"

@dataclass
class Not(LogicNode):
    """Nodo para negación"""
    operand: LogicNode
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        return not self.operand.evaluate(assignment)
    
    def get_variables(self) -> Set[str]:
        return self.operand.get_variables()
    
    def __str__(self) -> str:
        return f"-{self.operand}"
    
    def to_pretty_string(self) -> str:
        return f"¬{self.operand.to_pretty_string()}"

@dataclass
class BinaryOp(LogicNode):
    """Clase base para operadores binarios"""
    left: LogicNode
    right: LogicNode
    
    def get_variables(self) -> Set[str]:
        return self.left.get_variables() | self.right.get_variables()

@dataclass
class And(BinaryOp):
    """Nodo para conjunción"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        return self.left.evaluate(assignment) and self.right.evaluate(assignment)
    
    def __str__(self) -> str:
        return f"({self.left} ^ {self.right})"
    
    def to_pretty_string(self) -> str:
        return f"({self.left.to_pretty_string()} ∧ {self.right.to_pretty_string()})"

@dataclass
class Or(BinaryOp):
    """Nodo para disyunción"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        return self.left.evaluate(assignment) or self.right.evaluate(assignment)
    
    def __str__(self) -> str:
        return f"({self.left} v {self.right})"
    
    def to_pretty_string(self) -> str:
        return f"({self.left.to_pretty_string()} ∨ {self.right.to_pretty_string()})"

@dataclass
class Implies(BinaryOp):
    """Nodo para implicación"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        left_val = self.left.evaluate(assignment)
        right_val = self.right.evaluate(assignment)
        return not left_val or right_val  # p -> q ≡ -p v q
    
    def __str__(self) -> str:
        return f"({self.left} -> {self.right})"
    
    def to_pretty_string(self) -> str:
        return f"({self.left.to_pretty_string()} → {self.right.to_pretty_string()})"

@dataclass
class Biconditional(BinaryOp):
    """Nodo para bicondicional"""
    
    def evaluate(self, assignment: Dict[str, bool]) -> bool:
        left_val = self.left.evaluate(assignment)
        right_val = self.right.evaluate(assignment)
        return left_val == right_val  # p <-> q ≡ (p -> q) ^ (q -> p)
    
    def __str__(self) -> str:
        return f"({self.left} <-> {self.right})"
    
    def to_pretty_string(self) -> str:
        return f"({self.left.to_pretty_string()} ↔ {self.right.to_pretty_string()})"

class LogicParser:
    """Parser para fórmulas lógicas usando precedencia de operadores"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0
    
    def error(self, message: str = "Error de sintaxis"):
        if self.current < len(self.tokens):
            token = self.tokens[self.current]
            raise ValueError(f"{message} en posición {token.position}, token: {token.value}")
        else:
            raise ValueError(f"{message} al final de la entrada")
    
    def peek(self) -> Token:
        """Mira el token actual sin consumirlo"""
        if self.current >= len(self.tokens):
            return Token(TokenType.EOF, '', -1)
        return self.tokens[self.current]
    
    def consume(self, expected_type: TokenType = None) -> Token:
        """Consume el token actual"""
        if self.current >= len(self.tokens):
            self.error("Fin inesperado de entrada")
        
        token = self.tokens[self.current]
        if expected_type and token.type != expected_type:
            self.error(f"Se esperaba {expected_type.value}, se encontró {token.type.value}")
        
        self.current += 1
        return token
    
    def parse(self) -> LogicNode:
        """Punto de entrada del parser"""
        result = self.parse_biconditional()
        if self.peek().type != TokenType.EOF:
            self.error("Tokens extra después de la fórmula")
        return result
    
    def parse_biconditional(self) -> LogicNode:
        """Parsea bicondicionales (menor precedencia)"""
        left = self.parse_implication()
        
        while self.peek().type == TokenType.BICONDITIONAL:
            self.consume(TokenType.BICONDITIONAL)
            right = self.parse_implication()
            left = Biconditional(left, right)
        
        return left
    
    def parse_implication(self) -> LogicNode:
        """Parsea implicaciones"""
        left = self.parse_or()
        
        while self.peek().type == TokenType.IMPLIES:
            self.consume(TokenType.IMPLIES)
            right = self.parse_or()
            left = Implies(left, right)
        
        return left
    
    def parse_or(self) -> LogicNode:
        """Parsea disyunciones"""
        left = self.parse_and()
        
        while self.peek().type == TokenType.OR:
            self.consume(TokenType.OR)
            right = self.parse_and()
            left = Or(left, right)
        
        return left
    
    def parse_and(self) -> LogicNode:
        """Parsea conjunciones"""
        left = self.parse_not()
        
        while self.peek().type == TokenType.AND:
            self.consume(TokenType.AND)
            right = self.parse_not()
            left = And(left, right)
        
        return left
    
    def parse_not(self) -> LogicNode:
        """Parsea negaciones"""
        if self.peek().type == TokenType.NOT:
            self.consume(TokenType.NOT)
            operand = self.parse_not()  # Permitir negaciones anidadas
            return Not(operand)
        
        return self.parse_primary()
    
    def parse_primary(self) -> LogicNode:
        """Parsea elementos primarios (variables, constantes y expresiones entre paréntesis)"""
        token = self.peek()
        
        if token.type == TokenType.VARIABLE:
            self.consume(TokenType.VARIABLE)
            return Variable(token.value)
        
        elif token.type == TokenType.TRUE:
            self.consume(TokenType.TRUE)
            return TrueConstant()
        
        elif token.type == TokenType.FALSE:
            self.consume(TokenType.FALSE)
            return FalseConstant()
        
        elif token.type == TokenType.LPAREN:
            self.consume(TokenType.LPAREN)
            result = self.parse_biconditional()
            self.consume(TokenType.RPAREN)
            return result
        
        else:
            self.error(f"Se esperaba variable, constante o '(', se encontró {token.value}")

def parse_formula(formula_str: str) -> LogicNode:
    """Función de conveniencia para parsear una fórmula"""
    lexer = LogicLexer(formula_str)
    tokens = lexer.tokenize()
    parser = LogicParser(tokens)
    return parser.parse()

def test_parser():
    """Pruebas del parser"""
    test_cases = [
        "p",
        "-p",
        "p ^ q",
        "p v q", 
        "p -> q",
        "p <-> q",
        "(p ^ q) -> r",
        "-p v (q ^ r)",
        "(-q v r) -> p",
        "p -> (q -> r)",
        "(p -> q) -> r",
        "--p",
        "p ^ q ^ r",
        "p v q v r"
    ]
    
    for test in test_cases:
        try:
            print(f"Entrada: {test}")
            ast = parse_formula(test)
            print(f"  AST: {ast}")
            print(f"  Pretty: {ast.to_pretty_string()}")
            print(f"  Variables: {ast.get_variables()}")
            print()
        except Exception as e:
            print(f"  Error: {e}")
            print()

if __name__ == "__main__":
    test_parser()
