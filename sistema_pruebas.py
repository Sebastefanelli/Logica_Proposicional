"""
Sistema de demostración automática para lógica proposicional
Utiliza las reglas de equivalencia e implicación para verificar argumentos
"""

from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from parser import LogicNode, parse_formula
from evaluador import SemanticEvaluator
from equivalencias import EquivalenceRules, LogicRule

@dataclass
class ProofStep:
    """Representa un paso en una demostración"""
    step_number: int
    formula: LogicNode
    justification: str
    rule_used: Optional[str] = None
    from_steps: Optional[List[int]] = None

class ProofSystem:
    """Sistema de demostración automática"""
    
    def __init__(self):
        self.evaluator = SemanticEvaluator()
        self.rules = EquivalenceRules()
    
    def verify_argument(self, premises: List[str], conclusion: str) -> Dict[str, any]:
        """Verifica si un argumento es válido y trata de construir una demostración"""
        
        # Parsear premisas y conclusión
        premise_formulas = [parse_formula(p) for p in premises]
        conclusion_formula = parse_formula(conclusion)
        
        # Verificar validez semánticamente
        is_valid = self.evaluator.is_valid_inference(premise_formulas, conclusion_formula)
        
        result = {
            'premises': premises,
            'conclusion': conclusion,
            'is_valid': is_valid,
            'counterexample': None,
            'proof_steps': [],
            'proof_found': False
        }
        
        if not is_valid:
            # Si no es válido, encontrar contraejemplo
            result['counterexample'] = self.evaluator.get_counterexample(premise_formulas, conclusion_formula)
            return result
        
        # Si es válido, intentar construir una demostración
        proof_steps = self.construct_proof(premise_formulas, conclusion_formula)
        
        if proof_steps:
            result['proof_steps'] = proof_steps
            result['proof_found'] = True
        
        return result
    
    def construct_proof(self, premises: List[LogicNode], conclusion: LogicNode) -> List[ProofStep]:
        """Intenta construir una demostración usando las reglas disponibles"""
        
        proof_steps = []
        current_formulas = []
        
        # Agregar las premisas como pasos iniciales
        for i, premise in enumerate(premises):
            step = ProofStep(
                step_number=i + 1,
                formula=premise,
                justification="Premisa"
            )
            proof_steps.append(step)
            current_formulas.append(premise)
        
        # Intentar derivar la conclusión con múltiples estrategias
        max_attempts = 50  # Aumentar intentos
        attempt = 0
        used_transformations = set()
        
        while attempt < max_attempts:
            attempt += 1
            
            # Verificar si ya tenemos la conclusión
            for formula in current_formulas:
                if self.evaluator.are_equivalent(formula, conclusion):
                    return proof_steps
            
            # Intentar aplicar reglas de inferencia
            inference_result = self._try_inference_rules(current_formulas, conclusion)
            
            if inference_result:
                new_formula, justification, from_steps = inference_result
                transformation_key = f"{justification}:{str(new_formula)}"
                
                # Verificar si ya hicimos esta transformación
                if transformation_key in used_transformations:
                    continue
                
                # Verificar si ya tenemos esta fórmula para evitar duplicados
                formula_exists = any(self.evaluator.are_equivalent(new_formula, f) for f in current_formulas)
                
                if not formula_exists:
                    step = ProofStep(
                        step_number=len(proof_steps) + 1,
                        formula=new_formula,
                        justification=justification,
                        rule_used=justification.split(' (')[0],
                        from_steps=from_steps
                    )
                    proof_steps.append(step)
                    current_formulas.append(new_formula)
                    used_transformations.add(transformation_key)
                    
                    # Verificar si llegamos a la conclusión
                    if self.evaluator.are_equivalent(new_formula, conclusion):
                        return proof_steps
                    
                    # Reiniciar el contador si hicimos progreso
                    attempt = 0
                else:
                    used_transformations.add(transformation_key)
            else:
                # Si no encontramos reglas aplicables, intentar estrategias más agresivas
                if attempt > 10:
                    break
        
        # Si no pudimos construir una demostración completa, devolver lo que tenemos
        return proof_steps
    
    def _try_inference_rules(self, current_formulas: List[LogicNode], target: LogicNode, used_rules: Set[str] = None) -> Optional[Tuple[LogicNode, str, List[int]]]:
        """Intenta aplicar reglas de inferencia a las fórmulas actuales"""
        
        # Intentar Modus Ponens: si tenemos p y p->q, derivar q
        for i, formula1 in enumerate(current_formulas):
            for j, formula2 in enumerate(current_formulas):
                if i != j:
                    # Verificar si formula2 es una implicación y formula1 es su antecedente
                    if hasattr(formula2, 'left') and hasattr(formula2, 'right'):
                        if (hasattr(formula2, '__class__') and 'Implies' in str(formula2.__class__) and
                            self.evaluator.are_equivalent(formula1, formula2.left)):
                            return formula2.right, f"Modus Ponens (pasos {i+1}, {j+1})", [i+1, j+1]
        
        # Intentar Modus Tollens: si tenemos p->q y -q, derivar -p
        for i, formula1 in enumerate(current_formulas):
            for j, formula2 in enumerate(current_formulas):
                if i != j:
                    if (hasattr(formula1, 'left') and hasattr(formula1, 'right') and
                        'Implies' in str(formula1.__class__)):
                        if (hasattr(formula2, 'operand') and 'Not' in str(formula2.__class__) and
                            self.evaluator.are_equivalent(formula2.operand, formula1.right)):
                            # Crear -p donde p es el antecedente
                            from parser import Not
                            neg_antecedent = Not(formula1.left)
                            return neg_antecedent, f"Modus Tollens (pasos {i+1}, {j+1})", [i+1, j+1]
        
        # Intentar Silogismo Disyuntivo: si tenemos p v q y -p, derivar q
        for i, formula1 in enumerate(current_formulas):
            for j, formula2 in enumerate(current_formulas):
                if i != j:
                    if (hasattr(formula1, 'left') and hasattr(formula1, 'right') and
                        'Or' in str(formula1.__class__)):
                        # Si formula2 es la negación del lado izquierdo
                        if (hasattr(formula2, 'operand') and 'Not' in str(formula2.__class__) and
                            self.evaluator.are_equivalent(formula2.operand, formula1.left)):
                            return formula1.right, f"Silogismo Disyuntivo (pasos {i+1}, {j+1})", [i+1, j+1]
                        # Si formula2 es la negación del lado derecho
                        elif (hasattr(formula2, 'operand') and 'Not' in str(formula2.__class__) and
                              self.evaluator.are_equivalent(formula2.operand, formula1.right)):
                            return formula1.left, f"Silogismo Disyuntivo (pasos {i+1}, {j+1})", [i+1, j+1]
        
        # Intentar aplicar reglas de equivalencia y transformaciones
        for i, formula in enumerate(current_formulas):
            # Contraposición: p -> q ≡ -q -> -p
            if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Implies' in str(formula.__class__):
                from parser import Not, Implies
                contrapositive = Implies(Not(formula.right), Not(formula.left))
                if not any(self.evaluator.are_equivalent(contrapositive, f) for f in current_formulas):
                    return contrapositive, f"Contraposición (paso {i+1})", [i+1]
            
            # De Morgan: -(p ^ q) ≡ -p v -q y -(p v q) ≡ -p ^ -q
            if hasattr(formula, 'operand') and 'Not' in str(formula.__class__):
                operand = formula.operand
                if hasattr(operand, 'left') and hasattr(operand, 'right'):
                    from parser import Not, And, Or
                    if 'And' in str(operand.__class__):
                        # -(p ^ q) ≡ -p v -q
                        demorgan = Or(Not(operand.left), Not(operand.right))
                        if not any(self.evaluator.are_equivalent(demorgan, f) for f in current_formulas):
                            return demorgan, f"De Morgan (paso {i+1})", [i+1]
                    elif 'Or' in str(operand.__class__):
                        # -(p v q) ≡ -p ^ -q
                        demorgan = And(Not(operand.left), Not(operand.right))
                        if not any(self.evaluator.are_equivalent(demorgan, f) for f in current_formulas):
                            return demorgan, f"De Morgan (paso {i+1})", [i+1]
            
            # Definición de implicación: p -> q ≡ -p v q
            if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Implies' in str(formula.__class__):
                from parser import Not, Or
                equivalent = Or(Not(formula.left), formula.right)
                if not any(self.evaluator.are_equivalent(equivalent, f) for f in current_formulas):
                    return equivalent, f"Definición de implicación (paso {i+1})", [i+1]
            
            # Simplificación: p ^ q ⊢ p, p ^ q ⊢ q
            if hasattr(formula, 'left') and hasattr(formula, 'right') and 'And' in str(formula.__class__):
                if not any(self.evaluator.are_equivalent(formula.left, f) for f in current_formulas):
                    return formula.left, f"Simplificación (paso {i+1})", [i+1]
                if not any(self.evaluator.are_equivalent(formula.right, f) for f in current_formulas):
                    return formula.right, f"Simplificación (paso {i+1})", [i+1]
            
            # Inferencia de negación: si tenemos -p, podemos inferir -(p ^ q) para cualquier q
            if hasattr(formula, 'operand') and 'Not' in str(formula.__class__):
                negated_var = formula.operand
                # Buscar conjunciones que contengan esta variable en implicaciones
                for j, other_formula in enumerate(current_formulas):
                    if i != j and hasattr(other_formula, 'left') and hasattr(other_formula, 'right'):
                        # Si es una implicación A -> (p ^ q) y tenemos -p, podemos derivar -(p ^ q)
                        if 'Implies' in str(other_formula.__class__):
                            consequent = other_formula.right
                            if hasattr(consequent, 'left') and hasattr(consequent, 'right') and 'And' in str(consequent.__class__):
                                # Verificar si la variable negada está en la conjunción
                                left_match = str(consequent.left) == str(negated_var)
                                right_match = str(consequent.right) == str(negated_var)
                                
                                if left_match or right_match:
                                    from parser import Not
                                    negated_conjunction = Not(consequent)
                                    if not any(self.evaluator.are_equivalent(negated_conjunction, f) for f in current_formulas):
                                        return negated_conjunction, f"Inferencia de negación (pasos {i+1}, {j+1})", [i+1, j+1]
                        # Si tenemos una conjunción directa
                        elif 'And' in str(other_formula.__class__):
                            left_match = str(other_formula.left) == str(negated_var)
                            right_match = str(other_formula.right) == str(negated_var)
                            
                            if left_match or right_match:
                                from parser import Not
                                negated_conjunction = Not(other_formula)
                                if not any(self.evaluator.are_equivalent(negated_conjunction, f) for f in current_formulas):
                                    return negated_conjunction, f"Inferencia de negación (pasos {i+1}, {j+1})", [i+1, j+1]
        
        return None
    
    def format_proof(self, proof_steps: List[ProofStep]) -> str:
        """Formatea una demostración para mostrarla"""
        if not proof_steps:
            return "No se pudo construir una demostración."
        
        formatted = "demostracion paso a paso:\n"
        formatted += "=" * 60 + "\n"
        
        for step in proof_steps:
            if step.from_steps:
                from_info = f" [de pasos {', '.join(map(str, step.from_steps))}]"
            else:
                from_info = ""
            formatted += f"{step.step_number}. {step.formula.to_pretty_string()} ({step.justification}){from_info}\n"
        
        return formatted
    
    def analyze_complex_argument(self, premises: List[str], conclusion: str) -> Dict[str, any]:
        """Análisis completo de un argumento complejo"""
        
        result = self.verify_argument(premises, conclusion)
        
        # Información adicional
        premise_formulas = [parse_formula(p) for p in premises]
        conclusion_formula = parse_formula(conclusion)
        
        # Analizar cada premisa individualmente
        premise_analyses = []
        for i, premise in enumerate(premise_formulas):
            analysis = self.evaluator.analyze_formula(premise)
            premise_analyses.append({
                'premise_number': i + 1,
                'formula': premises[i],
                'is_tautology': analysis['is_tautology'],
                'is_contradiction': analysis['is_contradiction'],
                'variables': analysis['variables']
            })
        
        # Analizar la conclusión
        conclusion_analysis = self.evaluator.analyze_formula(conclusion_formula)
        
        result.update({
            'premise_analyses': premise_analyses,
            'conclusion_analysis': {
                'formula': conclusion,
                'is_tautology': conclusion_analysis['is_tautology'],
                'is_contradiction': conclusion_analysis['is_contradiction'],
                'variables': conclusion_analysis['variables']
            },
            'all_variables': set().union(*[p.get_variables() for p in premise_formulas], 
                                       conclusion_formula.get_variables())
        })
        
        return result
    
    def interactive_proof_checker(self, premises: List[str], conclusion: str):
        """Verificador interactivo de demostraciones"""
        print("=== Verificador de argumentos logicos ===\n")
        
        print("PREMISAS:")
        for i, premise in enumerate(premises, 1):
            print(f"  {i}. {premise}")
        
        print(f"\nCONCLUSIÓN: {conclusion}\n")
        
        result = self.analyze_complex_argument(premises, conclusion)
        
        print("ANÁLISIS:")
        print(f"Es válido el argumento? {'SÍ' if result['is_valid'] else 'NO'}")
        
        if not result['is_valid']:
            print(f"\nCONTRAEJEMPLO:")
            if result['counterexample']:
                for var, value in result['counterexample'].items():
                    print(f"  {var} = {'Verdadero' if value else 'Falso'}")
            print("\nCon estas asignaciones, todas las premisas son verdaderas pero la conclusión es falsa.")
        else:
            print("\nEl argumento es válido. En toda interpretación donde las premisas son verdaderas, la conclusión también lo es.")
            
            if result['proof_found'] and result['proof_steps']:
                print(f"\n{self.format_proof(result['proof_steps'])}")
            else:
                print("\nIntentando construir demostración...")
                # Intentar una demostración más agresiva
                premise_formulas = [parse_formula(p) for p in premises]
                conclusion_formula = parse_formula(conclusion)
                detailed_proof = self.construct_proof(premise_formulas, conclusion_formula)
                
                if detailed_proof and len(detailed_proof) > len(premise_formulas):
                    print(f"\n{self.format_proof(detailed_proof)}")
                else:
                    print("\nNo se pudo construir una demostración formal automáticamente.")
                    print("El argumento es válido por análisis semántico, pero requiere pasos más complejos.")
        
        # Mostrar análisis adicional
        print(f"\nVARIABLES UTILIZADAS: {', '.join(sorted(result['all_variables']))}")
        
        print(f"\nANÁLISIS DE PREMISAS:")
        for analysis in result['premise_analyses']:
            status = []
            if analysis['is_tautology']:
                status.append("tautología")
            elif analysis['is_contradiction']:
                status.append("contradicción")
            else:
                status.append("contingencia")
            
            print(f"  Premisa {analysis['premise_number']}: {analysis['formula']} ({', '.join(status)})")
        
        conclusion_status = []
        if result['conclusion_analysis']['is_tautology']:
            conclusion_status.append("tautología")
        elif result['conclusion_analysis']['is_contradiction']:
            conclusion_status.append("contradicción")
        else:
            conclusion_status.append("contingencia")
        
        print(f"\nANÁLISIS DE CONCLUSIÓN: {result['conclusion_analysis']['formula']} ({', '.join(conclusion_status)})")

def test_proof_system():
    """Pruebas del sistema de demostración"""
    proof_system = ProofSystem()
    
    # Casos de prueba
    test_cases = [
        # Modus Ponens válido
        {
            'premises': ['p -> q', 'p'],
            'conclusion': 'q',
            'description': 'Modus Ponens'
        },
        
        # Modus Tollens válido
        {
            'premises': ['p -> q', '-q'],
            'conclusion': '-p',
            'description': 'Modus Tollens'
        },
        
        # Silogismo hipotético válido
        {
            'premises': ['p -> q', 'q -> r'],
            'conclusion': 'p -> r',
            'description': 'Silogismo hipotético'
        },
        
        # Argumento inválido
        {
            'premises': ['p -> q'],
            'conclusion': 'q',
            'description': 'Afirmación del consecuente (inválido)'
        },
        
        # Caso complejo del usuario
        {
            'premises': ['(-q v r) -> p', 'p -> (s v w)', '-g ^ -u', '-u -> -w', '-q'],
            'conclusion': 'c',
            'description': 'Ejemplo del usuario'
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"CASO DE PRUEBA {i}: {test_case['description']}")
        print('='*60)
        
        proof_system.interactive_proof_checker(
            test_case['premises'], 
            test_case['conclusion']
        )

if __name__ == "__main__":
    test_proof_system()
