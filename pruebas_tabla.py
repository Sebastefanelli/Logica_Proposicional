"""
Sistema basado directamente en la tabla de equivalencias e implicaciones
Si es válido semánticamente, debe poder demostrar usando las reglas de la tabla
"""

from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from parser import LogicNode, parse_formula, Variable, Not, And, Or, Implies, Biconditional
from evaluador import SemanticEvaluator
from sistema_pruebas import ProofStep

class TableBasedProofSystem:
    """Sistema que aplica sistemáticamente todas las reglas hasta encontrar la demostración"""
    
    def __init__(self):
        self.evaluator = SemanticEvaluator()
    
    def solve_with_table_rules(self, premises: List[LogicNode], conclusion: LogicNode) -> Dict[str, any]:
        """Resuelve usando sistemáticamente todas las reglas de la tabla"""
        
        # Verificar validez
        is_valid = self.evaluator.is_valid_inference(premises, conclusion)
        
        result = {
            'is_valid': is_valid,
            'counterexample': None,
            'proof_steps': [],
            'proof_constructed': False
        }
        
        if not is_valid:
            result['counterexample'] = self.evaluator.get_counterexample(premises, conclusion)
            return result
        
        # Si es válido, aplicar sistemáticamente todas las reglas hasta encontrar la demostración
        proof_steps = self._systematic_rule_application(premises, conclusion)
        
        result['proof_steps'] = proof_steps
        result['proof_constructed'] = True
        
        return result
    
    def _systematic_rule_application(self, premises: List[LogicNode], conclusion: LogicNode) -> List[ProofStep]:
        """Aplica sistemáticamente todas las reglas hasta encontrar la demostración"""
        
        proof_steps = []
        all_formulas = []
        
        # Agregar premisas
        for i, premise in enumerate(premises):
            step = ProofStep(
                step_number=i + 1,
                formula=premise,
                justification="Premisa"
            )
            proof_steps.append(step)
            all_formulas.append(premise)
        
        # Aplicar reglas sistemáticamente
        max_rounds = 10
        
        for round_num in range(max_rounds):
            new_formulas_this_round = []
            
            # Verificar si ya tenemos la conclusión
            for formula in all_formulas:
                if self.evaluator.are_equivalent(formula, conclusion):
                    return proof_steps
            
            # Aplicar todas las reglas posibles a todas las fórmulas
            
            # 1. Simplificación: p ∧ q ⊢ p, q
            for i, formula in enumerate(all_formulas):
                if hasattr(formula, 'left') and hasattr(formula, 'right') and 'And' in str(formula.__class__):
                    for component in [formula.left, formula.right]:
                        if not any(self.evaluator.are_equivalent(component, f) for f in all_formulas):
                            step = ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=component,
                                justification=f"Simplificación (paso {i+1})",
                                from_steps=[i+1]
                            )
                            proof_steps.append(step)
                            new_formulas_this_round.append(component)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 1a. Eliminación de bicondicional: x ↔ y ⊢ x → y, y → x
            new_formulas_this_round = []
            for i, formula in enumerate(all_formulas):
                if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Biconditional' in str(formula.__class__):
                    # De x ↔ y derivar x → y
                    forward_impl = Implies(formula.left, formula.right)
                    if not any(self.evaluator.are_equivalent(forward_impl, f) for f in all_formulas):
                        step = ProofStep(
                            step_number=len(proof_steps) + 1,
                            formula=forward_impl,
                            justification=f"Eliminación de bicondicional (paso {i+1})",
                            from_steps=[i+1]
                        )
                        proof_steps.append(step)
                        new_formulas_this_round.append(forward_impl)
                    
                    # De x ↔ y derivar y → x
                    backward_impl = Implies(formula.right, formula.left)
                    if not any(self.evaluator.are_equivalent(backward_impl, f) for f in all_formulas):
                        step = ProofStep(
                            step_number=len(proof_steps) + 1,
                            formula=backward_impl,
                            justification=f"Eliminación de bicondicional (paso {i+1})",
                            from_steps=[i+1]
                        )
                        proof_steps.append(step)
                        new_formulas_this_round.append(backward_impl)
            
            all_formulas.extend(new_formulas_this_round)

            
            # 1b. Introducción de conjunción: p, q ⊢ p ∧ q
            # Solo construir conjunciones que sean útiles (conclusión o antecedente de implicación)
            new_formulas_this_round = []
            
            # Identificar qué conjunciones necesitamos
            needed_conjunctions = []
            
            # La conclusión es una conjunción?
            if hasattr(conclusion, 'left') and hasattr(conclusion, 'right') and 'And' in str(conclusion.__class__):
                needed_conjunctions.append(conclusion)
            
            # Alguna implicación tiene una conjunción como antecedente?
            for formula in all_formulas:
                if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Implies' in str(formula.__class__):
                    if hasattr(formula.left, 'left') and hasattr(formula.left, 'right') and 'And' in str(formula.left.__class__):
                        needed_conjunctions.append(formula.left)
            
            # Construir las conjunciones necesarias si tenemos ambos componentes
            for needed_conj in needed_conjunctions:
                if not any(self.evaluator.are_equivalent(needed_conj, f) for f in all_formulas):
                    # Buscar ambos componentes
                    left_idx = None
                    right_idx = None
                    
                    for i, formula in enumerate(all_formulas):
                        if self.evaluator.are_equivalent(formula, needed_conj.left):
                            left_idx = i
                        if self.evaluator.are_equivalent(formula, needed_conj.right):
                            right_idx = i
                    
                    # Si tenemos ambos componentes, construir la conjunción
                    if left_idx is not None and right_idx is not None:
                        result = And(needed_conj.left, needed_conj.right)
                        if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                            step = ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=result,
                                justification=f"Introducción de conjunción (pasos {left_idx+1}, {right_idx+1})",
                                from_steps=[left_idx+1, right_idx+1]
                            )
                            proof_steps.append(step)
                            new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 1c. Introducción de disyunción (Adición): p ⊢ p ∨ q
            # Solo construir disyunciones que sean útiles
            new_formulas_this_round = []
            
            # Identificar qué disyunciones necesitamos
            needed_disjunctions = []
            
            # La conclusión es una disyunción?
            if hasattr(conclusion, 'left') and hasattr(conclusion, 'right') and 'Or' in str(conclusion.__class__):
                needed_disjunctions.append(conclusion)
            
            # Alguna implicación tiene una disyunción como antecedente?
            for formula in all_formulas:
                if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Implies' in str(formula.__class__):
                    if hasattr(formula.left, 'left') and hasattr(formula.left, 'right') and 'Or' in str(formula.left.__class__):
                        needed_disjunctions.append(formula.left)
            
            # Construir las disyunciones necesarias si tenemos al menos un componente
            for needed_disj in needed_disjunctions:
                if not any(self.evaluator.are_equivalent(needed_disj, f) for f in all_formulas):
                    # Buscar si tenemos el componente izquierdo o derecho
                    left_idx = None
                    right_idx = None
                    
                    for i, formula in enumerate(all_formulas):
                        if self.evaluator.are_equivalent(formula, needed_disj.left):
                            left_idx = i
                        if self.evaluator.are_equivalent(formula, needed_disj.right):
                            right_idx = i
                    
                    # Si tenemos al menos un componente, construir la disyunción
                    if left_idx is not None:
                        result = Or(needed_disj.left, needed_disj.right)
                        if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                            step = ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=result,
                                justification=f"Adición (paso {left_idx+1})",
                                from_steps=[left_idx+1]
                            )
                            proof_steps.append(step)
                            new_formulas_this_round.append(result)
                    elif right_idx is not None:
                        result = Or(needed_disj.left, needed_disj.right)
                        if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                            step = ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=result,
                                justification=f"Adición (paso {right_idx+1})",
                                from_steps=[right_idx+1]
                            )
                            proof_steps.append(step)
                            new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)

            
            # 2. Silogismo Disyuntivo: p ∨ q, ¬p ⊢ q
            new_formulas_this_round = []
            for i, f1 in enumerate(all_formulas):
                for j, f2 in enumerate(all_formulas):
                    if i != j and hasattr(f1, 'left') and hasattr(f1, 'right') and 'Or' in str(f1.__class__):
                        if (hasattr(f2, 'operand') and 'Not' in str(f2.__class__)):
                            if self.evaluator.are_equivalent(f2.operand, f1.left):
                                result = f1.right
                                if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                    step = ProofStep(
                                        step_number=len(proof_steps) + 1,
                                        formula=result,
                                        justification=f"Silogismo Disyuntivo (pasos {i+1}, {j+1})",
                                        from_steps=[i+1, j+1]
                                    )
                                    proof_steps.append(step)
                                    new_formulas_this_round.append(result)
                            elif self.evaluator.are_equivalent(f2.operand, f1.right):
                                result = f1.left
                                if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                    step = ProofStep(
                                        step_number=len(proof_steps) + 1,
                                        formula=result,
                                        justification=f"Silogismo Disyuntivo (pasos {i+1}, {j+1})",
                                        from_steps=[i+1, j+1]
                                    )
                                    proof_steps.append(step)
                                    new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 3. Modus Ponens: p, p → q ⊢ q
            new_formulas_this_round = []
            for i, f1 in enumerate(all_formulas):
                for j, f2 in enumerate(all_formulas):
                    if i != j and hasattr(f2, 'left') and hasattr(f2, 'right') and 'Implies' in str(f2.__class__):
                        if self.evaluator.are_equivalent(f1, f2.left):
                            result = f2.right
                            if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                step = ProofStep(
                                    step_number=len(proof_steps) + 1,
                                    formula=result,
                                    justification=f"Modus Ponens (pasos {i+1}, {j+1})",
                                    from_steps=[i+1, j+1]
                                )
                                proof_steps.append(step)
                                new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 4. Modus Tollens: p → q, ¬q ⊢ ¬p
            new_formulas_this_round = []
            for i, f1 in enumerate(all_formulas):
                for j, f2 in enumerate(all_formulas):
                    if i != j and hasattr(f1, 'left') and hasattr(f1, 'right') and 'Implies' in str(f1.__class__):
                        # Caso 1: p→q, ¬q ⊢ ¬p
                        if (hasattr(f2, 'operand') and 'Not' in str(f2.__class__) and
                            self.evaluator.are_equivalent(f2.operand, f1.right)):
                            result = Not(f1.left)
                            if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                step = ProofStep(
                                    step_number=len(proof_steps) + 1,
                                    formula=result,
                                    justification=f"Modus Tollens (pasos {i+1}, {j+1})",
                                    from_steps=[i+1, j+1]
                                )
                                proof_steps.append(step)
                                new_formulas_this_round.append(result)
                        # Caso 2: p→¬q, q ⊢ ¬p
                        elif (hasattr(f1.right, 'operand') and 'Not' in str(f1.right.__class__) and
                              self.evaluator.are_equivalent(f1.right.operand, f2)):
                            result = Not(f1.left)
                            if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                step = ProofStep(
                                    step_number=len(proof_steps) + 1,
                                    formula=result,
                                    justification=f"Modus Tollens (pasos {i+1}, {j+1})",
                                    from_steps=[i+1, j+1]
                                )
                                proof_steps.append(step)
                                new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 5. De Morgan: ¬(p ∨ q) ≡ ¬p ∧ ¬q, ¬(p ∧ q) ≡ ¬p ∨ ¬q
            new_formulas_this_round = []
            for i, formula in enumerate(all_formulas):
                if hasattr(formula, 'operand') and 'Not' in str(formula.__class__):
                    operand = formula.operand
                    if hasattr(operand, 'left') and hasattr(operand, 'right'):
                        if 'Or' in str(operand.__class__):
                            result = And(Not(operand.left), Not(operand.right))
                            if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                step = ProofStep(
                                    step_number=len(proof_steps) + 1,
                                    formula=result,
                                    justification=f"De Morgan (paso {i+1})",
                                    from_steps=[i+1]
                                )
                                proof_steps.append(step)
                                new_formulas_this_round.append(result)
                        elif 'And' in str(operand.__class__):
                            result = Or(Not(operand.left), Not(operand.right))
                            if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                step = ProofStep(
                                    step_number=len(proof_steps) + 1,
                                    formula=result,
                                    justification=f"De Morgan (paso {i+1})",
                                    from_steps=[i+1]
                                )
                                proof_steps.append(step)
                                new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 6. Doble negación: ¬¬p ≡ p
            new_formulas_this_round = []
            for i, formula in enumerate(all_formulas):
                if (hasattr(formula, 'operand') and 'Not' in str(formula.__class__) and
                    hasattr(formula.operand, 'operand') and 'Not' in str(formula.operand.__class__)):
                    result = formula.operand.operand
                    if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                        step = ProofStep(
                            step_number=len(proof_steps) + 1,
                            formula=result,
                            justification=f"Doble negación (paso {i+1})",
                            from_steps=[i+1]
                        )
                        proof_steps.append(step)
                        new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 7. Casos disyuntivos: análisis por casos
            new_formulas_this_round = []
            
            # Si tenemos p y ¬p ∨ q, podemos derivar q
            for i, f1 in enumerate(all_formulas):
                for j, f2 in enumerate(all_formulas):
                    if i != j:
                        # Si f1 es una variable y f2 es una disyunción que contiene ¬f1
                        if hasattr(f2, 'left') and hasattr(f2, 'right') and 'Or' in str(f2.__class__):
                            # Verificar ¬p ∨ q con p
                            if (hasattr(f2.left, 'operand') and 'Not' in str(f2.left.__class__) and
                                self.evaluator.are_equivalent(f2.left.operand, f1)):
                                result = f2.right
                                if not any(self.evaluator.are_equivalent(result, f) for f in all_formulas):
                                    step = ProofStep(
                                        step_number=len(proof_steps) + 1,
                                        formula=result,
                                        justification=f"Silogismo Disyuntivo (pasos {i+1}, {j+1})",
                                        from_steps=[i+1, j+1]
                                    )
                                    proof_steps.append(step)
                                    new_formulas_this_round.append(result)
            
            all_formulas.extend(new_formulas_this_round)
            
            # 8. Análisis por casos para disyunciones
            # Si necesitamos r ∨ ¬u, podemos derivarlo si podemos mostrar que en todos los casos se cumple
            if hasattr(conclusion, 'left') and hasattr(conclusion, 'right') and 'Or' in str(conclusion.__class__):
                # Verificar si ya tenemos algún componente
                for i, formula in enumerate(all_formulas):
                    if (self.evaluator.are_equivalent(formula, conclusion.left) or
                        self.evaluator.are_equivalent(formula, conclusion.right)):
                        # Ya tenemos un componente de la disyunción objetivo
                        if not any(self.evaluator.are_equivalent(conclusion, f) for f in all_formulas):
                            step = ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=conclusion,
                                justification=f"Adición disyuntiva (paso {i+1})",
                                from_steps=[i+1]
                            )
                            proof_steps.append(step)
                            all_formulas.append(conclusion)
                            return proof_steps
                
                # Si no tenemos ningún componente directo, intentar análisis por casos
                # Para r ∨ ¬u, necesitamos mostrar que: (s → r) ∧ (¬s → ¬u) ⊢ r ∨ ¬u
                case_analysis_step = self._try_case_analysis(all_formulas, conclusion, proof_steps)
                if case_analysis_step:
                    proof_steps.append(case_analysis_step)
                    all_formulas.append(case_analysis_step.formula)
                    return proof_steps
            
            # Verificar si llegamos a la conclusión al final de cada ronda
            for formula in all_formulas:
                if self.evaluator.are_equivalent(formula, conclusion):
                    return proof_steps
        
        return proof_steps
    
    def _try_case_analysis(self, formulas: List[LogicNode], conclusion: LogicNode, proof_steps: List[ProofStep]) -> Optional[ProofStep]:
        """Intenta análisis por casos para disyunciones"""
        
        # Para una conclusión r ∨ ¬u, buscar si tenemos s → r y ¬s → ¬u
        if hasattr(conclusion, 'left') and hasattr(conclusion, 'right') and 'Or' in str(conclusion.__class__):
            
            # Buscar implicaciones que lleven a los componentes de la conclusión
            implications_to_left = []
            implications_to_right = []
            
            for i, formula in enumerate(formulas):
                if hasattr(formula, 'left') and hasattr(formula, 'right') and 'Implies' in str(formula.__class__):
                    if self.evaluator.are_equivalent(formula.right, conclusion.left):
                        implications_to_left.append((formula, i))
                    elif self.evaluator.are_equivalent(formula.right, conclusion.right):
                        implications_to_right.append((formula, i))
            
            # Si tenemos s → r y ¬s → ¬u, podemos derivar r ∨ ¬u por análisis de casos
            if implications_to_left and implications_to_right:
                for (impl1, idx1) in implications_to_left:
                    for (impl2, idx2) in implications_to_right:
                        # Verificar si los antecedentes son contradictorios (s y ¬s)
                        if (hasattr(impl2.left, 'operand') and 'Not' in str(impl2.left.__class__) and
                            self.evaluator.are_equivalent(impl1.left, impl2.left.operand)):
                            
                            # Análisis por casos: s → r, ¬s → ¬u ⊢ r ∨ ¬u
                            return ProofStep(
                                step_number=len(proof_steps) + 1,
                                formula=conclusion,
                                justification=f"Análisis por casos (pasos {idx1+1}, {idx2+1})",
                                from_steps=[idx1+1, idx2+1]
                            )
        
        return None
    
    def format_proof(self, proof_steps: List[ProofStep]) -> str:
        """Formatea la demostración"""
        if not proof_steps:
            return "No se pudo construir una demostración."
        
        formatted = "Demostracion paso a paso:\n"
        formatted += "=" * 60 + "\n"
        
        for step in proof_steps:
            if step.from_steps:
                from_info = f" [de pasos {', '.join(map(str, step.from_steps))}]"
            else:
                from_info = ""
            formatted += f"{step.step_number}. {step.formula.to_pretty_string()} ({step.justification}){from_info}\n"
        
        return formatted

def test_table_system():
    """Prueba el sistema basado en tabla"""
    system = TableBasedProofSystem()
    
    # Tu ejemplo problemático
    premises = [
        parse_formula("p v q"),
        parse_formula("-p v (s -> r)"),
        parse_formula("-s -> -u"),
        parse_formula("-q")
    ]
    conclusion = parse_formula("r v -u")
    
    print("Sistema basado en tabla de reglas:")
    print("=" * 60)
    
    print("PREMISAS:")
    for i, p in enumerate(premises, 1):
        print(f"  {i}. {p.to_pretty_string()}")
    print(f"CONCLUSIÓN: {conclusion.to_pretty_string()}")
    print()
    
    result = system.solve_with_table_rules(premises, conclusion)
    
    print(f"Es válido? {result['is_valid']}")
    
    if result['is_valid']:
        if result['proof_steps']:
            print(f"\n{system.format_proof(result['proof_steps'])}")
            
            for step in result['proof_steps']:
                if system.evaluator.are_equivalent(step.formula, conclusion):
                    print("\nDemostracion completa")
                    break
            else:
                print("\nEl argumento es valido pero no se completo la demostracion")
                print("    Esto indica que necesitamos mas reglas en la tabla")
        else:
            print("ERROR: No se pudieron construir pasos")
    else:
        print(f"Contraejemplo: {result['counterexample']}")

if __name__ == "__main__":
    test_table_system()
