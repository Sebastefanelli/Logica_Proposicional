"""
Sistema principal de lógica proposicional
Interfaz para ingresar argumentos y verificar su validez usando reglas de equivalencia
"""

import sys
import re
from typing import List, Dict, Optional
from parser import parse_formula, LogicNode
from sistema_pruebas import ProofSystem
from evaluador import SemanticEvaluator
from equivalencias import EquivalenceRules

class LogicSystemInterface:
    """Interfaz principal del sistema de lógica proposicional"""
    
    def __init__(self):
        self.proof_system = ProofSystem()
        self.evaluator = SemanticEvaluator()
        self.rules = EquivalenceRules()
    
    def parse_input(self, text: str) -> Dict[str, any]:
        """Parsea la entrada del usuario en formato de argumento lógico"""
        lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        premises = []
        conclusion = None
        
        # Buscar la línea que contiene "por lo tanto" o similar
        conclusion_indicators = ['por lo tanto', 'therefore', 'luego', 'entonces', '∴']
        conclusion_line_idx = None
        
        for i, line in enumerate(lines):
            line_lower = line.lower()
            for indicator in conclusion_indicators:
                if indicator in line_lower:
                    conclusion_line_idx = i
                    # Extraer la conclusión después del indicador
                    parts = line.split(indicator, 1)
                    if len(parts) > 1:
                        conclusion = parts[1].strip()
                    break
            if conclusion_line_idx is not None:
                break
        
        # Si no se encontró indicador explícito, asumir que la última línea es la conclusión
        if conclusion_line_idx is None and lines:
            conclusion_line_idx = len(lines) - 1
            conclusion = lines[-1]
        
        # Las líneas anteriores son premisas
        if conclusion_line_idx is not None:
            premises = lines[:conclusion_line_idx]
            if not conclusion:
                conclusion = lines[conclusion_line_idx]
        
        return {
            'premises': premises,
            'conclusion': conclusion,
            'raw_input': text
        }
    
    def format_formula_for_display(self, formula_str: str) -> str:
        """Formatea una fórmula para mostrar con símbolos más legibles"""
        # Reemplazar operadores por símbolos más legibles
        formatted = formula_str
        formatted = formatted.replace('->', '→')
        formatted = formatted.replace('<->', '↔')
        formatted = formatted.replace('^', '∧')
        formatted = formatted.replace('v', '∨')
        formatted = formatted.replace('-', '¬')
        return formatted
    
    def analyze_argument(self, premises: List[str], conclusion: str) -> Dict[str, any]:
        """Analiza un argumento completo y proporciona información detallada"""
        
        print(" analizando argumento...")
        print("=" * 60)
        
        # Mostrar el argumento formateado
        print("PREMISAS:")
        for i, premise in enumerate(premises, 1):
            formatted = self.format_formula_for_display(premise)
            print(f"  {i}. {formatted}")
        
        print(f"\nCONCLUSIÓN: {self.format_formula_for_display(conclusion)}")
        print()
        
        # Verificar validez del argumento
        try:
            result = self.proof_system.analyze_complex_argument(premises, conclusion)
            
            # Mostrar resultado principal
            if result['is_valid']:
                print("Resultado: El argumento es VÁLIDO")
                print("   Las premisas implican lógicamente la conclusión.")
            else:
                print("Resultado: El argumento es INVÁLIDO")
                print("   Las premisas no implican lógicamente la conclusión.")
            
            print()
            
            # Mostrar detalles adicionales
            if not result['is_valid'] and result['counterexample']:
                print(" CONTRAEJEMPLO:")
                print("   Con las siguientes asignaciones de verdad:")
                for var, value in sorted(result['counterexample'].items()):
                    status = "Verdadero" if value else "Falso"
                    print(f"     {var} = {status}")
                print("   Todas las premisas son verdaderas pero la conclusión es falsa.")
                print()
            
            # Mostrar análisis de variables
            all_vars = sorted(result['all_variables'])
            print(f"VARIABLES PROPOSICIONALES: {', '.join(all_vars)}")
            print()
            
            # Análisis de cada premisa
            print("ANÁLISIS DE PREMISAS:")
            for analysis in result['premise_analyses']:
                status_parts = []
                if analysis['is_tautology']:
                    status_parts.append("Tautología")
                elif analysis['is_contradiction']:
                    status_parts.append("Contradicción")
                else:
                    status_parts.append("Contingencia")
                
                formatted_formula = self.format_formula_for_display(analysis['formula'])
                status = " | ".join(status_parts)
                print(f"   P{analysis['premise_number']}: {formatted_formula} [{status}]")
            
            # Análisis de la conclusión
            conclusion_status_parts = []
            if result['conclusion_analysis']['is_tautology']:
                conclusion_status_parts.append("Tautología")
            elif result['conclusion_analysis']['is_contradiction']:
                conclusion_status_parts.append("Contradicción")
            else:
                conclusion_status_parts.append("Contingencia")
            
            formatted_conclusion = self.format_formula_for_display(result['conclusion_analysis']['formula'])
            conclusion_status = " | ".join(conclusion_status_parts)
            print(f"   C:  {formatted_conclusion} [{conclusion_status}]")
            print()
            
            # Mostrar demostración si es válido
            if result['is_valid']:
                # Usar siempre el sistema completo para mejores demostraciones
                print("\nIntentando construir demostración...")
                # Intentar una demostración completa
                premise_formulas = [parse_formula(p) for p in premises]
                conclusion_formula = parse_formula(conclusion)
                
                # Usar el sistema basado en tabla que garantiza encontrar la demostración
                try:
                    from pruebas_tabla import TableBasedProofSystem
                    table_system = TableBasedProofSystem()
                    result_with_proof = table_system.solve_with_table_rules(premise_formulas, conclusion_formula)
                    detailed_proof = result_with_proof['proof_steps']
                    
                    # Verificar si llegamos a la conclusión
                    proof_complete = False
                    if detailed_proof:
                        for step in detailed_proof:
                            if table_system.evaluator.are_equivalent(step.formula, conclusion_formula):
                                proof_complete = True
                                break
                    
                    if detailed_proof and len(detailed_proof) > len(premise_formulas):
                        print(f"\n{table_system.format_proof(detailed_proof)}")
                        if proof_complete:
                            print("\n Demostracion completa")
                        result['proof_constructed'] = True
                    else:
                        # Solo mostrar si realmente no se pudo construir nada
                        print("\nNo se pudo construir una demostración automática completa.")
                        result['proof_constructed'] = False
                except ImportError:
                    print("\nNo se pudo construir una demostración formal automáticamente.")
                    print("El argumento es válido por análisis semántico, pero requiere pasos más complejos.")
            
            # Solo mostrar "reglas aplicables" si no se pudo construir demostración
            if not (result['is_valid'] and result.get('proof_constructed', False)):
                self._show_applicable_rules(premises, conclusion, result)
            
            return result
            
        except Exception as e:
            print(f" ERROR: No se pudo analizar el argumento: {str(e)}")
            return {'error': str(e)}
    
    def _show_applicable_rules(self, premises: List[str], conclusion: str, result: Dict[str, any]):
        """Muestra las reglas lógicas que se podrían aplicar"""
        print("REGLAS APLICABLES:")
        
        try:
            # Verificar reglas conocidas
            premise_formulas = [parse_formula(p) for p in premises]
            conclusion_formula = parse_formula(conclusion)
            
            rules_found = []
            
            # Verificar Modus Ponens
            if len(premise_formulas) >= 2:
                for i, p1 in enumerate(premise_formulas):
                    for j, p2 in enumerate(premise_formulas):
                        if i != j:
                            # Si p2 es una implicación y p1 es su antecedente
                            if (hasattr(p2, 'left') and hasattr(p2, 'right') and
                                'Implies' in str(p2.__class__)):
                                if self.evaluator.are_equivalent(p1, p2.left):
                                    if self.evaluator.are_equivalent(p2.right, conclusion_formula):
                                        rules_found.append("Modus Ponens")
            
            # Verificar Modus Tollens
            if len(premise_formulas) >= 2:
                for i, p1 in enumerate(premise_formulas):
                    for j, p2 in enumerate(premise_formulas):
                        if i != j:
                            if (hasattr(p1, 'left') and hasattr(p1, 'right') and
                                'Implies' in str(p1.__class__)):
                                if (hasattr(p2, 'operand') and 'Not' in str(p2.__class__) and
                                    self.evaluator.are_equivalent(p2.operand, p1.right)):
                                    neg_antecedent = parse_formula(f"-({p1.left})")
                                    if self.evaluator.are_equivalent(neg_antecedent, conclusion_formula):
                                        rules_found.append("Modus Tollens")
            
            if rules_found:
                for rule in rules_found:
                    print(f"    {rule}")
            else:
                print("   No se detectaron reglas de inferencia estándar aplicables.")
                if result['is_valid']:
                    print("   El argumento es válido pero requiere una demostración más compleja.")
            
        except Exception as e:
            print(f"   Error al analizar reglas: {str(e)}")
        
        print()
    
    def _show_manual_proof_hint(self, premises: List[str], conclusion: str):
        """Muestra pistas para construir la demostración manual"""
        print("Para este argumento, intente los siguientes pasos:")
        print("1. Identifique implicaciones y sus negaciones")
        print("2. Aplique Modus Tollens donde sea posible")
        print("3. Use contraposición en implicaciones complejas") 
        print("4. Aplique leyes de De Morgan a negaciones de conjunciones/disyunciones")
        print("5. Use simplificación en conjunciones para extraer componentes")
        print("\nReglas útiles:")
        print("- Modus Tollens: p→q, ¬q ⊢ ¬p")
        print("- Contraposición: p→q ≡ ¬q→¬p") 
        print("- De Morgan: ¬(p∨q) ≡ ¬p∧¬q, ¬(p∧q) ≡ ¬p∨¬q")
        print("- Simplificación: p∧q ⊢ p")
        
        # Análisis específico del argumento
        try:
            premise_formulas = [parse_formula(p) for p in premises]
            conclusion_formula = parse_formula(conclusion)
            
            print(f"\nPara llegar a '{conclusion}':")
            
            # Buscar implicaciones que podrían usar Modus Tollens
            for i, premise in enumerate(premise_formulas, 1):
                if hasattr(premise, 'left') and hasattr(premise, 'right') and 'Implies' in str(premise.__class__):
                    print(f"- Examine la premisa {i}: {self.format_formula_for_display(str(premise))}")
                    print(f"  Si puede derivar la negación de '{premise.right}', use Modus Tollens")
            
        except Exception as e:
            print(f"Error en análisis específico: {str(e)}")
    
    def interactive_mode(self):
        """Modo interactivo del sistema"""
        print("Sistema de logica proposicional")
        print("=" * 50)
        print("Ingrese su argumento lógico.")
        print("Formato esperado:")
        print("  Premisa 1")
        print("  Premisa 2")
        print("  ...")
        print("  por lo tanto Conclusión")
        print()
        print("Operadores disponibles:")
        print("  Negación: -p")
        print("  Conjunción: p ^ q")
        print("  Disyunción: p v q") 
        print("  Implicación: p -> q")
        print("  Bicondicional: p <-> q")
        print("  Paréntesis: (p ^ q) -> r")
        print(" caracteres reservados T(tautologia) C(contradiccion)")
        print()
        print("Escriba 'salir' para terminar.")
        print("=" * 50)
        
        while True:
            print("\nIngrese su argumento (termine con una línea vacía):")
            
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip() == '':
                        break
                    if line.strip().lower() == 'salir':
                        print("¡Hasta luego!")
                        return
                    lines.append(line)
                except KeyboardInterrupt:
                    print("\n¡Hasta luego!")
                    return
            
            if not lines:
                continue
            
            # Unir las líneas y parsear
            input_text = '\n'.join(lines)
            parsed = self.parse_input(input_text)
            
            if not parsed['premises'] or not parsed['conclusion']:
                print(" Error: No se pudieron identificar las premisas y conclusión.")
                print("   Asegúrese de usar 'por lo tanto' para indicar la conclusión.")
                continue
            
            # Analizar el argumento
            self.analyze_argument(parsed['premises'], parsed['conclusion'])
    
    def process_file(self, filename: str):
        """Procesa un archivo con argumentos lógicos"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            parsed = self.parse_input(content)
            
            if not parsed['premises'] or not parsed['conclusion']:
                print("Error: No se pudieron identificar las premisas y conclusión en el archivo.")
                return
            
            print(f"PROCESANDO ARCHIVO: {filename}")
            self.analyze_argument(parsed['premises'], parsed['conclusion'])
            
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo '{filename}'")
        except Exception as e:
            print(f"Error al procesar el archivo: {str(e)}")

def main():
    """Función principal"""
    system = LogicSystemInterface()
    
    if len(sys.argv) > 1:
        # Procesar archivo
        filename = sys.argv[1]
        system.process_file(filename)
    else:
        # Modo interactivo
        system.interactive_mode()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        test_example()
    else:
        main()
