"""
Evaluador semántico para fórmulas de lógica proposicional
Maneja tablas de verdad, tautologías, contradicciones y equivalencias
"""

from typing import List, Dict, Set, Tuple, Iterator
from itertools import product
from parser import LogicNode, parse_formula

class SemanticEvaluator:
    """Evaluador semántico para fórmulas lógicas"""
    
    def __init__(self):
        pass
    
    def generate_truth_assignments(self, variables: Set[str]) -> Iterator[Dict[str, bool]]:
        """Genera todas las asignaciones de verdad posibles para las variables"""
        var_list = sorted(list(variables))  # Orden consistente
        for values in product([False, True], repeat=len(var_list)):
            yield dict(zip(var_list, values))
    
    def evaluate_formula(self, formula: LogicNode, assignment: Dict[str, bool]) -> bool:
        """Evalúa una fórmula bajo una asignación específica"""
        return formula.evaluate(assignment)
    
    def build_truth_table(self, formula: LogicNode) -> List[Tuple[Dict[str, bool], bool]]:
        """Construye la tabla de verdad completa para una fórmula"""
        variables = formula.get_variables()
        truth_table = []
        
        for assignment in self.generate_truth_assignments(variables):
            result = self.evaluate_formula(formula, assignment)
            truth_table.append((assignment.copy(), result))
        
        return truth_table
    
    def is_tautology(self, formula: LogicNode) -> bool:
        """Verifica si una fórmula es una tautología"""
        truth_table = self.build_truth_table(formula)
        return all(result for _, result in truth_table)
    
    def is_contradiction(self, formula: LogicNode) -> bool:
        """Verifica si una fórmula es una contradicción"""
        truth_table = self.build_truth_table(formula)
        return all(not result for _, result in truth_table)
    
    def is_contingency(self, formula: LogicNode) -> bool:
        """Verifica si una fórmula es una contingencia (ni tautología ni contradicción)"""
        return not self.is_tautology(formula) and not self.is_contradiction(formula)
    
    def are_equivalent(self, formula1: LogicNode, formula2: LogicNode) -> bool:
        """Verifica si dos fórmulas son lógicamente equivalentes"""
        # Obtener todas las variables de ambas fórmulas
        all_variables = formula1.get_variables() | formula2.get_variables()
        
        # Verificar que tengan el mismo valor en todas las asignaciones
        for assignment in self.generate_truth_assignments(all_variables):
            result1 = self.evaluate_formula(formula1, assignment)
            result2 = self.evaluate_formula(formula2, assignment)
            if result1 != result2:
                return False
        
        return True
    
    def is_valid_inference(self, premises: List[LogicNode], conclusion: LogicNode) -> bool:
        """Verifica si una inferencia es válida (si las premisas implican la conclusión)"""
        # Obtener todas las variables
        all_variables = set()
        for premise in premises:
            all_variables |= premise.get_variables()
        all_variables |= conclusion.get_variables()
        
        # Verificar que en toda asignación donde todas las premisas son verdaderas,
        # la conclusión también sea verdadera
        for assignment in self.generate_truth_assignments(all_variables):
            # Si todas las premisas son verdaderas
            if all(premise.evaluate(assignment) for premise in premises):
                # La conclusión también debe ser verdadera
                if not conclusion.evaluate(assignment):
                    return False
        
        return True
    
    def get_counterexample(self, premises: List[LogicNode], conclusion: LogicNode) -> Dict[str, bool]:
        """Encuentra un contraejemplo si la inferencia no es válida"""
        all_variables = set()
        for premise in premises:
            all_variables |= premise.get_variables()
        all_variables |= conclusion.get_variables()
        
        for assignment in self.generate_truth_assignments(all_variables):
            # Si todas las premisas son verdaderas pero la conclusión es falsa
            if (all(premise.evaluate(assignment) for premise in premises) and 
                not conclusion.evaluate(assignment)):
                return assignment
        
        return None  # No hay contraejemplo (la inferencia es válida)
    
    def print_truth_table(self, formula: LogicNode):
        """Imprime la tabla de verdad de una fórmula"""
        variables = sorted(list(formula.get_variables()))
        truth_table = self.build_truth_table(formula)
        
        # Encabezado
        header = " | ".join(variables) + f" | {formula}"
        print(header)
        print("-" * len(header))
        
        # Filas
        for assignment, result in truth_table:
            row_values = [str(assignment[var]).upper()[0] for var in variables]  # T/F
            row = " | ".join(row_values) + f" | {str(result).upper()[0]}"
            print(row)
    
    def analyze_formula(self, formula: LogicNode) -> Dict[str, any]:
        """Análisis completo de una fórmula"""
        analysis = {
            'formula': str(formula),
            'pretty_formula': formula.to_pretty_string(),
            'variables': formula.get_variables(),
            'is_tautology': self.is_tautology(formula),
            'is_contradiction': self.is_contradiction(formula),
            'is_contingency': self.is_contingency(formula),
            'truth_table': self.build_truth_table(formula)
        }
        return analysis

def test_semantic_evaluator():
    """Pruebas del evaluador semántico"""
    evaluator = SemanticEvaluator()
    
    test_formulas = [
        "p v -p",           # Tautología
        "p ^ -p",           # Contradicción
        "p -> q",           # Contingencia
        "p <-> p",          # Tautología
        "(p -> q) <-> (-q -> -p)"  # Tautología (contraposición)
    ]
    
    for formula_str in test_formulas:
        print(f"=== Analizando: {formula_str} ===")
        formula = parse_formula(formula_str)
        analysis = evaluator.analyze_formula(formula)
        
        print(f"Fórmula: {analysis['pretty_formula']}")
        print(f"Variables: {analysis['variables']}")
        print(f"Es tautología: {analysis['is_tautology']}")
        print(f"Es contradicción: {analysis['is_contradiction']}")
        print(f"Es contingencia: {analysis['is_contingency']}")
        print("\nTabla de verdad:")
        evaluator.print_truth_table(formula)
        print("\n" + "="*50 + "\n")

def test_inference():
    """Prueba de inferencias válidas"""
    evaluator = SemanticEvaluator()
    
    # Modus Ponens
    premises = [parse_formula("p -> q"), parse_formula("p")]
    conclusion = parse_formula("q")
    
    print("=== Modus Ponens ===")
    print("Premisas: p -> q, p")
    print("Conclusión: q")
    
    is_valid = evaluator.is_valid_inference(premises, conclusion)
    print(f"Es válida la inferencia? {is_valid}")
    
    if not is_valid:
        counterexample = evaluator.get_counterexample(premises, conclusion)
        print(f"Contraejemplo: {counterexample}")
    
    print("\n" + "="*30 + "\n")
    
    # Ejemplo inválido
    premises = [parse_formula("p -> q")]
    conclusion = parse_formula("q")
    
    print("=== Inferencia Inválida ===")
    print("Premisas: p -> q")
    print("Conclusión: q")
    
    is_valid = evaluator.is_valid_inference(premises, conclusion)
    print(f"Es válida la inferencia? {is_valid}")
    
    if not is_valid:
        counterexample = evaluator.get_counterexample(premises, conclusion)
        print(f"Contraejemplo: {counterexample}")

if __name__ == "__main__":
    test_semantic_evaluator()
    test_inference()
