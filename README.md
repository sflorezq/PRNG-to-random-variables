# Simulador de Variables Aleatorias y Generadores Pseudoaleatorios

Aplicación de escritorio desarrollada en **Python** con interfaz gráfica en **Tkinter** para la generación y validación estadística de números pseudoaleatorios $U(0,1)$, así como la simulación Monte Carlo y el cálculo teórico exacto de distribuciones de probabilidad.

---

## ¿Qué hace el programa?

El sistema guía al usuario paso a paso mediante ventanas interactivas para resolver problemas de probabilidad y simulación estocástica:

1. **Selección y parametrización de distribuciones de probabilidad:**
   * **Continuas:** Exponencial ($\mu$), Uniforme ($a, b$), Normal ($\mu, \sigma$ mediante *Box-Muller* o *Teorema del Límite Central con 12 números*) y Erlang ($k, \mu$).
   * **Discretas:** Poisson ($\lambda$) y Binomial ($n, p$).
2. **Generación o carga de números pseudoaleatorios $U(0,1)$:**
   * Permite generar secuencias usando **algoritmos clásicos** o importar muestras externas desde archivos de **Excel** (`.xlsx`, `.xls`).
3. **Validación estadística automática:**
   * Evalúa la uniformidad e independencia de los números $U(0,1)$ antes de simular, aplicando pruebas de hipótesis con un nivel de confianza del $95\%$ ($\alpha = 0.05$).
4. **Cálculo comparativo (Teórico vs. Simulado):**
   * Resuelve probabilidades acumuladas $P(X < a)$, de intervalo $P(a < X < b)$, de cola superior $P(X > a)$ y el valor esperado $E[X]$, contrastando el resultado analítico exacto con el estimado empírico obtenido a partir de las muestras generadas.
5. **Exportación de resultados:**
   * Permite guardar el reporte completo en texto plano (`.txt`) y exportar los números pseudoaleatorios generados a una hoja de cálculo de Excel (`.xlsx`).

---

## Arquitectura y Estructura del Proyecto

El proyecto sigue una **Arquitectura en Capas** desacoplada que separa el núcleo matemático de los servicios y la interfaz de usuario:

```text
proyecto_simulacion/
├── number_generator.py     # Capa Core: Algoritmos de generación pseudoaleatoria y análisis de periodo
├── distribuciones.py       # Capa Core: Modelos teóricos y transformadas inversas de distribuciones
├── stadistic_test.py       # Capa Servicios: Pruebas estadísticas de bondad de ajuste e independencia
├── file_loader.py          # Capa Servicios: Lectura y exportación en Excel (.xlsx) y texto (.txt)
├── simulador_service.py    # Capa Servicios: Orquestador que conecta generadores, pruebas y distribuciones
└── main_ui.py              # Capa Presentación: Interfaz gráfica de usuario con Tkinter
```

### Detalle de los módulos

* **`number_generator.py`:** Implementa la clase abstracta `GeneradorBase` y la subclase `GeneradorModular`. Incluye los generadores:
  * *Congruencial Mixto* ($X_{n+1} = (aX_n + c) \bmod m$)
  * *Congruencial Multiplicativo* ($X_{n+1} = (aX_n) \bmod m$)
  * *Congruencial Cuadrático* ($X_{n+1} = (aX_n^2 + bX_n + c) \bmod m$)
  * *Blum Blum Shub* ($X_{n+1} = X_n^2 \bmod (p \cdot q)$)
  * *Generador Aditivo* ($X_{n} = (X_{n-1} + X_{n-k}) \bmod m$)
  * *Cuadrados Medios* (algoritmo no modular de Von Neumann)
  * Cada generador cuenta con el método `calcular_periodo()` para detectar la longitud del ciclo y la cola transitoria.
* **`distribuciones.py`:** Aplica el *Patrón Estrategia* mediante la clase abstracta `Distribucion`, garantizando que todas las distribuciones implementen la misma interfaz para calcular probabilidades teóricas y transformar muestras uniformes en variables aleatorias.
* **`stadistic_test.py`:** Ejecuta las pruebas de **Medias**, **Kolmogorov-Smirnov**, **Frecuencias** ($\chi^2$ con 5 intervalos) y **Póker** (análisis de 5 decimales), devolviendo resultados estructurados sin acoplarse a la consola.
* **`file_loader.py`:** Gestiona la lectura de columnas numéricas en Excel (normalizando los valores al intervalo abierto $(0,1)$ para evitar errores logarítmicos) y la generación de reportes.
* **`simulador_service.py` y `main_ui.py`:** Coordinan el flujo de trabajo completo y presentan los resultados en pantalla.

---

## Requisitos e Instalación

### Dependencias
Asegúrate de tener **Python 3.10 o superior** e instala las librerías científicas y de manejo de hojas de cálculo:

```bash
pip install scipy pandas openpyxl
```

*(Nota: `tkinter` viene incluido por defecto en las instalaciones estándar de Python).*

---

## Cómo ejecutar el programa

1. Verifica que los nombres de los archivos coincidan con las importaciones de `main_ui.py` y `simulador_service.py`:
   * `number_generator.py`
   * `distribuciones.py`
   * `stadistic_test.py`
   * `file_loader.py`
   * `simulador_service.py`
   * `main_ui.py`
2. Ejecuta el punto de entrada desde la terminal:

```bash
python main_ui.py
```

3. Sigue las ventanas emergentes en orden:
   * **Paso 1:** Elige la distribución de probabilidad e ingresa sus parámetros.
   * **Paso 2:** Elige un generador pseudoaleatorio (junto con su semilla, módulo y cantidad de números) o selecciona un archivo Excel existente.
   * **Paso 3:** Marca las preguntas de probabilidad o valor esperado que deseas evaluar.
   * **Paso 4:** Revisa el reporte generado en pantalla y, si lo deseas, expórtalo a `.txt` o `.xlsx`.