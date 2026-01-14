# Sistema de Lógica Proposicional

Un sistema completo para el análisis, evaluación y demostración automática de argumentos en lógica proposicional.

## Características

- **Análisis Sintáctico**: Lexer y parser completos para fórmulas lógicas
- **Evaluación Semántica**: Verificación de tautologías, contradicciones y validez de argumentos
- **Sistema de Reglas**: Implementa reglas de equivalencia e implicación lógica estándar
- **Demostración Automática**: Intenta construir demostraciones formales de argumentos válidos

## Operadores y Constantes Soportados

| Elemento | Símbolo | Descripción |
|----------|---------|-------------|
| Negación | `-p` | ¬p |
| Conjunción | `p ^ q` | p ∧ q |
| Disyunción | `p v q` | p ∨ q |
| Implicación | `p -> q` | p → q |
| Bicondicional | `p <-> q` | p ↔ q |
| Tautología | `T` | ⊤ (siempre verdadero) |
| Contradicción | `C` | ⊥ (siempre falso) |
| Paréntesis | `(p ^ q) -> r` | Agrupación |

## Uso

### Modo Interactivo

```bash
python main.py
```

Ingrese su argumento en el formato:
```
Premisa 1
Premisa 2
...
por lo tanto Conclusión
```

### Ejemplo de Uso

```
x <-> y
y -> z
z -> w
x
por lo tanto w
```

### Procesamiento desde Archivo

```bash
python main.py argumento.txt
```

## Funcionalidades del Sistema

### 1. Análisis de Validez
- Verifica si las premisas implican lógicamente la conclusión
- Proporciona contraejemplos cuando el argumento es inválido

### 2. Análisis de Fórmulas
- Identifica tautologías, contradicciones y contingencias
- Extrae variables proposicionales
- Construye tablas de verdad

### 3. Detección de Reglas
- Identifica reglas de inferencia aplicables:
  - Modus Ponens
  - Modus Tollens
  - Silogismo Hipotético
  - Silogismo Disyuntivo
  - etc

### 4. Reglas de Equivalencia Implementadas
- Leyes de identidad
- Leyes de dominación
- Leyes idempotentes
- Doble negación
- Leyes conmutativas
- Leyes asociativas
- Leyes distributivas
- Leyes de De Morgan
- Leyes de absorción
- Definición de implicación
- Contraposición
- Definición de bicondicional

## Ejemplos de Prueba

### Argumento Válido (Modus Ponens)
```
p -> q
p
por lo tanto q
```

### Argumento Inválido (Afirmación del Consecuente)
```
p -> q
q
por lo tanto p
```

### Argumento Complejo
```
a v b
-a
b -> (g ^ d)
por lo tanto g
```

## Estructura del Proyecto

- `lexer.py`: Análisis léxico de fórmulas lógicas
- `parser.py`: Parser y construcción de AST
- `evaluador.py`: Evaluación semántica y tablas de verdad
- `equivalencias.py`: Sistema de reglas de equivalencia e implicación
- `sistema_pruebas.py`: Sistema de demostración automática
- `main.py`: Interfaz principal del sistema

## Dependencias

El sistema está implementado en Python puro, sin dependencias externas.

## Salida del Sistema

Para cada argumento analizado, el sistema proporciona:

1. **Resultado de Validez**: Válido o Inválido
2. **Contraejemplo**: Cuando es inválido, muestra asignaciones de verdad
3. **Variables**: Lista de todas las variables proposicionales
4. **Análisis Individual**: Tipo de cada premisa y conclusión
5. **Reglas Aplicables**: Reglas de inferencia detectadas
6. **Demostración**: Pasos de demostración cuando es posible
