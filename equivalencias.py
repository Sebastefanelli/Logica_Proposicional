"""
Sistema de reglas de equivalencia e implicación lógica
Basado en las tablas dadas en la catedra (matematica discreta)
"""

from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from parser import LogicNode, parse_formula, Variable, Not, And, Or, Implies, Biconditional
from evaluador import SemanticEvaluator

@dataclass
class LogicRule:
    """Representa una regla lógica (equivalencia o implicación)"""
    name: str
    left_pattern: str
    right_pattern: str
    rule_type: str  # 'equivalence' o 'implication'
    description: str

class EquivalenceRules:
    """Sistema de reglas de equivalencia e implicación lógica"""
    
    def __init__(self):
        self.evaluator = SemanticEvaluator()
        self.equivalence_rules = self._init_equivalence_rules()
        self.implication_rules = self._init_implication_rules()
        self.all_rules = self.equivalence_rules + self.implication_rules
    
    def _init_equivalence_rules(self) -> List[LogicRule]:
        return [
            # Leyes de identidad
            LogicRule("Identidad conjunción", "p ^ T", "p", "equivalence", 
                     "p ∧ T ≡ p"),
            LogicRule("Identidad disyunción", "p v C", "p", "equivalence", 
                     "p ∨ C ≡ p"),
            
            # Leyes de dominación
            LogicRule("Dominación conjunción", "p ^ C", "C", "equivalence", 
                     "p ∧ C ≡ C"),
            LogicRule("Dominación disyunción", "p v T", "T", "equivalence", 
                     "p ∨ T ≡ T"),
            
            # Leyes idempotencia
            LogicRule("Idempotencia conjunción", "p ^ p", "p", "equivalence", 
                     "p ∧ p ≡ p"),
            LogicRule("Idempotencia disyunción", "p v p", "p", "equivalence", 
                     "p ∨ p ≡ p"),
            
            # Leyes de doble negación
            LogicRule("Doble negación", "--p", "p", "equivalence", 
                     "¬¬p ≡ p"),
            
            # Leyes conmutativas
            LogicRule("Conmutatividad conjunción", "p ^ q", "q ^ p", "equivalence", 
                     "p ∧ q ≡ q ∧ p"),
            LogicRule("Conmutatividad disyunción", "p v q", "q v p", "equivalence", 
                     "p ∨ q ≡ q ∨ p"),
            
            # Leyes asociativas
            LogicRule("Asociatividad conjunción", "(p ^ q) ^ r", "p ^ (q ^ r)", "equivalence", 
                     "(p ∧ q) ∧ r ≡ p ∧ (q ∧ r)"),
            LogicRule("Asociatividad disyunción", "(p v q) v r", "p v (q v r)", "equivalence", 
                     "(p ∨ q) ∨ r ≡ p ∨ (q ∨ r)"),
            
            # Leyes distributivas
            LogicRule("Distributividad ∧ sobre ∨", "p ^ (q v r)", "(p ^ q) v (p ^ r)", "equivalence", 
                     "p ∧ (q ∨ r) ≡ (p ∧ q) ∨ (p ∧ r)"),
            LogicRule("Distributividad ∨ sobre ∧", "p v (q ^ r)", "(p v q) ^ (p v r)", "equivalence", 
                     "p ∨ (q ∧ r) ≡ (p ∨ q) ∧ (p ∨ r)"),
            
            # Leyes de De Morgan
            LogicRule("De Morgan conjunción", "-(p ^ q)", "-p v -q", "equivalence", 
                     "¬(p ∧ q) ≡ ¬p ∨ ¬q"),
            LogicRule("De Morgan disyunción", "-(p v q)", "-p ^ -q", "equivalence", 
                     "¬(p ∨ q) ≡ ¬p ∧ ¬q"),
            
            # Leyes de absorción
            LogicRule("Absorción 1", "p ^ (p v q)", "p", "equivalence", 
                     "p ∧ (p ∨ q) ≡ p"),
            LogicRule("Absorción 2", "p v (p ^ q)", "p", "equivalence", 
                     "p ∨ (p ∧ q) ≡ p"),
            
            # Leyes de negación
            LogicRule("Complemento conjunción", "p ^ -p", "C", "equivalence", 
                     "p ∧ ¬p ≡ C"),
            LogicRule("Complemento disyunción", "p v -p", "T", "equivalence", 
                     "p ∨ ¬p ≡ T"),
            
            # Negación de constantes
            LogicRule("Negación de T", "-T", "C", "equivalence", 
                     "¬T ≡ C"),
            LogicRule("Negación de C", "-C", "T", "equivalence", 
                     "¬C ≡ T"),
            
            # Equivalencias con implicación
            LogicRule("Definición implicación", "p -> q", "-p v q", "equivalence", 
                     "p → q ≡ ¬p ∨ q"),
            LogicRule("Contraposición", "p -> q", "-q -> -p", "equivalence", 
                     "p → q ≡ ¬q → ¬p"),
            
            # Equivalencias con bicondicional
            LogicRule("Definición bicondicional", "p <-> q", "(p -> q) ^ (q -> p)", "equivalence", 
                     "p ↔ q ≡ (p → q) ∧ (q → p)"),
            LogicRule("Bicondicional como equivalencia", "p <-> q", "(p ^ q) v (-p ^ -q)", "equivalence", 
                     "p ↔ q ≡ (p ∧ q) ∨ (¬p ∧ ¬q)"),
        ]
    
    def _init_implication_rules(self) -> List[LogicRule]:
        return [
            # Modus Ponens
            LogicRule("Modus Ponens", "p ^ (p -> q)", "q", "implication", 
                     "p, p → q ⊢ q"),
            
            # Modus Tollens
            LogicRule("Modus Tollens", "-q ^ (p -> q)", "-p", "implication", 
                     "¬q, p → q ⊢ ¬p"),
            
            # Silogismo hipotético
            LogicRule("Silogismo hipotético", "(p -> q) ^ (q -> r)", "p -> r", "implication", 
                     "p → q, q → r ⊢ p → r"),
            
            # Silogismo disyuntivo
            LogicRule("Silogismo disyuntivo", "(p v q) ^ -p", "q", "implication", 
                     "p ∨ q, ¬p ⊢ q"),
            
            # Adición
            LogicRule("Adición disyuntiva", "p", "p v q", "implication", 
                     "p ⊢ p ∨ q"),
            
            # Simplificación
            LogicRule("Simplificación", "p ^ q", "p", "implication", 
                     "p ∧ q ⊢ p"),
            
            # Conjunción
            LogicRule("Conjunción", "p ^ q", "p ^ q", "implication", 
                     "p, q ⊢ p ∧ q"),
            
            # Resolución
            LogicRule("Resolución", "(p v q) ^ (-p v r)", "q v r", "implication", 
                     "p ∨ q, ¬p ∨ r ⊢ q ∨ r"),
        ]
    
    def find_applicable_rules(self, formula: LogicNode) -> List[Tuple[LogicRule, LogicNode]]:
        """Encuentra todas las reglas aplicables a una fórmula"""
        applicable_rules = []
        
        for rule in self.all_rules:
            try:
                # Intentar aplicar la regla
                result = self.apply_rule(formula, rule)
                if result is not None:
                    applicable_rules.append((rule, result))
            except:
                # Si no se puede aplicar, continuar
                continue
        
        return applicable_rules
    
    def apply_rule(self, formula: LogicNode, rule: LogicRule) -> Optional[LogicNode]:
        """Intenta aplicar una regla específica a una fórmula"""
        try:
            left_pattern = parse_formula(rule.left_pattern)
            right_pattern = parse_formula(rule.right_pattern)
            
            # Verificar si la fórmula coincide con el patrón izquierdo
            if self._matches_pattern(formula, left_pattern):
                if rule.rule_type == "equivalence":
                    # Para equivalencias, verificar que sean realmente equivalentes
                    if self.evaluator.are_equivalent(formula, right_pattern):
                        return right_pattern
                elif rule.rule_type == "implication":
                    # Para implicaciones, verificar que la inferencia sea válida
                    if self.evaluator.is_valid_inference([formula], right_pattern):
                        return right_pattern
            
            # También intentar el patrón inverso para equivalencias
            if rule.rule_type == "equivalence" and self._matches_pattern(formula, right_pattern):
                if self.evaluator.are_equivalent(formula, left_pattern):
                    return left_pattern
            
        except Exception as e:
            # Si hay algún error, la regla no es aplicable
            pass
        
        return None
    
    def _matches_pattern(self, formula: LogicNode, pattern: LogicNode) -> bool:
        """Verifica si una fórmula coincide estructuralmente con un patrón"""
        # Esta es una implementación simplificada
        # En una implementación completa, se necesitaría unificación de patrones
        return str(formula) == str(pattern)
    
    def simplify_formula(self, formula: LogicNode, max_steps: int = 10) -> Tuple[LogicNode, List[str]]:
        """Simplifica una fórmula aplicando reglas de equivalencia"""
        current_formula = formula
        steps = []
        
        for i in range(max_steps):
            applicable_rules = self.find_applicable_rules(current_formula)
            
            if not applicable_rules:
                break
            
            # Elegir la primera regla aplicable 
            rule, new_formula = applicable_rules[0]
            
            if str(new_formula) == str(current_formula):
                break
            
            steps.append(f"Paso {i+1}: {rule.name} - {current_formula} ≡ {new_formula}")
            current_formula = new_formula
        
        return current_formula, steps
    
    def verify_equivalence(self, formula1_str: str, formula2_str: str) -> Dict[str, any]:
        """Verifica si dos fórmulas son equivalentes y muestra los pasos"""
        formula1 = parse_formula(formula1_str)
        formula2 = parse_formula(formula2_str)
        
        are_equivalent = self.evaluator.are_equivalent(formula1, formula2)
        
        # Intentar simplificar ambas fórmulas
        simplified1, steps1 = self.simplify_formula(formula1)
        simplified2, steps2 = self.simplify_formula(formula2)
        
        return {
            'formula1': formula1_str,
            'formula2': formula2_str,
            'are_equivalent': are_equivalent,
            'simplified1': str(simplified1),
            'simplified2': str(simplified2),
            'steps1': steps1,
            'steps2': steps2
        }
    
    def get_rule_by_name(self, name: str) -> Optional[LogicRule]:
        """Obtiene una regla por su nombre"""
        for rule in self.all_rules:
            if rule.name == name:
                return rule
        return None
    
    def list_all_rules(self) -> List[LogicRule]:
        """Lista todas las reglas disponibles"""
        return self.all_rules

def test_equivalence_rules():
    """Pruebas del sistema de reglas"""
    rules = EquivalenceRules()
    
    # Probar algunas equivalencias conocidas
    test_cases = [
        ("--p", "p"),  # Doble negación
        ("p ^ q", "q ^ p"),  # Conmutatividad
        ("-(p ^ q)", "-p v -q"),  # De Morgan
        ("p -> q", "-p v q"),  # Definición de implicación
    ]
    
    print("=== Verificación de Equivalencias ===\n")
    
    for formula1, formula2 in test_cases:
        print(f"Verificando: {formula1} ≡ {formula2}")
        result = rules.verify_equivalence(formula1, formula2)
        print(f"¿Son equivalentes? {result['are_equivalent']}")
        print(f"Simplificación de {formula1}: {result['simplified1']}")
        print(f"Simplificación de {formula2}: {result['simplified2']}")
        
        if result['steps1']:
            print("Pasos para la primera fórmula:")
            for step in result['steps1']:
                print(f"  {step}")
        
        if result['steps2']:
            print("Pasos para la segunda fórmula:")
            for step in result['steps2']:
                print(f"  {step}")
        
        print("-" * 50)
    
    # Listar todas las reglas disponibles
    print("\n=== Reglas Disponibles ===\n")
    
    print("Reglas de Equivalencia:")
    for rule in rules.equivalence_rules:
        print(f"  {rule.name}: {rule.description}")
    
    print("\nReglas de Implicación:")
    for rule in rules.implication_rules:
        print(f"  {rule.name}: {rule.description}")

if __name__ == "__main__":
    test_equivalence_rules()
