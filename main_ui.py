import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from distribuciones import Binomial, Erlang, Exponencial, Normal, Poisson, Uniforme
from number_generator import (
    AdditiveGenerator,
    BlumBlumShub,
    CongruencialCuadratico,
    CongruencialMixto,
    CongruencialMultiplicativo,
    CuadradosMedios,
)
from file_loader import GestorArchivos
from simulador_service import SimuladorService


class InterfazSimulador:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        generador_default = CongruencialMixto(seed=3, module=65536, multiplicative=47933, additive=7)
        self.simulador = SimuladorService(generador=generador_default)

    def seleccionar_distribucion(self) -> bool:
        opciones = ["Exponencial", "Uniforme", "Normal", "Erlang", "Poisson", "Binomial"]
        menu = "\n".join(f"{i}. {nombre}" for i, nombre in enumerate(opciones, 1))
        seleccion = simpledialog.askinteger(
            "Seleccionar Distribución",
            f"Seleccione la distribución:\n\n{menu}\n\nIngrese el número:",
            minvalue=1,
            maxvalue=len(opciones),
        )
        if not seleccion:
            return False

        nombre = opciones[seleccion - 1]
        try:
            if nombre == "Exponencial":
                media = simpledialog.askfloat("Exponencial", "Ingrese la media:", initialvalue=10.0)
                if media is None:
                    return False
                self.simulador.distribucion = Exponencial(media)

            elif nombre == "Uniforme":
                a = simpledialog.askfloat("Uniforme", "Ingrese a (límite inferior):", initialvalue=0.0)
                b = simpledialog.askfloat("Uniforme", "Ingrese b (límite superior):", initialvalue=1.0)
                if a is None or b is None:
                    return False
                self.simulador.distribucion = Uniforme(a, b)

            elif nombre == "Normal":
                mu = simpledialog.askfloat("Normal", "Ingrese μ (media):", initialvalue=0.0)
                sigma = simpledialog.askfloat("Normal", "Ingrese σ (desviación):", initialvalue=1.0)
                metodo_op = simpledialog.askstring(
                    "Método Normal", "1. 12 números aleatorios\n2. Box-Muller", initialvalue="2"
                )
                if mu is None or sigma is None or metodo_op not in ("1", "2"):
                    return False
                metodo = "12_numeros" if metodo_op == "1" else "box_muller"
                self.simulador.distribucion = Normal(mu, sigma, metodo)

            elif nombre == "Erlang":
                k = simpledialog.askinteger("Erlang", "Ingrese k (etapas):", initialvalue=2)
                media = simpledialog.askfloat("Erlang", "Ingrese la media:", initialvalue=10.0)
                if k is None or media is None:
                    return False
                self.simulador.distribucion = Erlang(k, media)

            elif nombre == "Poisson":
                lam = simpledialog.askfloat("Poisson", "Ingrese λ (tasa):", initialvalue=5.0)
                if lam is None:
                    return False
                self.simulador.distribucion = Poisson(lam)

            elif nombre == "Binomial":
                n = simpledialog.askinteger("Binomial", "Ingrese n (ensayos):", initialvalue=10)
                p = simpledialog.askfloat("Binomial", "Ingrese p (probabilidad):", initialvalue=0.5)
                if n is None or p is None:
                    return False
                self.simulador.distribucion = Binomial(n, p)

            return True
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))
            return False

    def configurar_numeros_aleatorios(self) -> bool:
        fuente = simpledialog.askstring(
            "Números Aleatorios",
            "1. Congruencial Mixto\n"
            "2. Congruencial Multiplicativo\n"
            "3. Congruencial Cuadrático\n"
            "4. Blum Blum Shub\n"
            "5. Generador Aditivo\n"
            "6. Cuadrados Medios\n"
            "7. Cargar desde Excel\n\nIngrese opción:",
            initialvalue="1",
        )
        if fuente == "7":
            ruta = filedialog.askopenfilename(filetypes=[("Archivos Excel", "*.xlsx *.xls")])
            if not ruta:
                return False
            try:
                numeros = GestorArchivos.cargar_excel(ruta)
                self.simulador.establecer_uniformes(numeros)
                messagebox.showinfo("Carga Exitosa", f"Se cargaron {len(numeros)} números.")
                return True
            except Exception as e:
                messagebox.showerror("Error de lectura", str(e))
                return False

        generador = self.simulador.generador
        try:
            if fuente == "2":
                seed = simpledialog.askinteger("Congruencial Multiplicativo", "Ingrese la semilla:")
                module = simpledialog.askinteger("Congruencial Multiplicativo", "Ingrese el módulo:")
                multiplicative = simpledialog.askinteger(
                    "Congruencial Multiplicativo", "Ingrese el multiplicador:"
                )
                if seed is None or module is None or multiplicative is None:
                    return False
                generador = CongruencialMultiplicativo(seed, module, multiplicative)

            elif fuente == "3":
                seed = simpledialog.askinteger("Congruencial Cuadrático", "Ingrese la semilla:")
                module = simpledialog.askinteger("Congruencial Cuadrático", "Ingrese el módulo:")
                a = simpledialog.askinteger("Congruencial Cuadrático", "Ingrese el parámetro a:")
                b = simpledialog.askinteger("Congruencial Cuadrático", "Ingrese el parámetro b:")
                c = simpledialog.askinteger("Congruencial Cuadrático", "Ingrese el parámetro c:")
                if seed is None or module is None or a is None or b is None or c is None:
                    return False
                generador = CongruencialCuadratico(seed, module, a, b, c)

            elif fuente == "4":
                seed = simpledialog.askinteger("Blum Blum Shub", "Ingrese la semilla:")
                p = simpledialog.askinteger("Blum Blum Shub", "Ingrese p:")
                q = simpledialog.askinteger("Blum Blum Shub", "Ingrese q:")
                if seed is None or p is None or q is None:
                    return False
                generador = BlumBlumShub(seed, p, q)

            elif fuente == "5":
                parametros_txt = simpledialog.askstring(
                    "Generador Aditivo",
                    "Ingrese los valores iniciales separados por comas:",
                    initialvalue="1, 2, 3, 5, 8",
                )
                module = simpledialog.askinteger("Generador Aditivo", "Ingrese el módulo:")
                k = simpledialog.askinteger("Generador Aditivo", "Ingrese k:")
                if parametros_txt is None or module is None or k is None:
                    return False
                parametros = [int(valor.strip()) for valor in parametros_txt.split(",")]
                if k < 1 or k >= len(parametros):
                    raise ValueError("k debe ser mayor que 0 y menor que la cantidad de valores iniciales.")
                generador = AdditiveGenerator(parametros, module, k)

            elif fuente == "6":
                seed = simpledialog.askinteger(
                    "Cuadrados Medios", "Ingrese la semilla (mínimo 2 dígitos):", minvalue=10
                )
                if seed is None:
                    return False
                generador = CuadradosMedios(seed)

            elif fuente != "1":
                return False

            cantidad = simpledialog.askinteger(
                "Cantidad", "¿Cuántos números desea generar?", initialvalue=100, minvalue=10, maxvalue=10000
            )
            if not cantidad:
                return False
            self.simulador.generador = generador
            self.simulador.generar_uniformes(cantidad)
            return True
        except ValueError as e:
            messagebox.showerror("Parámetros inválidos", str(e))
            return False

    def seleccionar_preguntas(self) -> list[dict]:
        preguntas = []
        if messagebox.askyesno("Preguntas", "¿Calcular P(X < a)?"):
            a = simpledialog.askfloat("P(X < a)", "Valor de a:", initialvalue=10.0)
            if a is not None:
                preguntas.append({"tipo": "probabilidad_menor_que", "a": a})

        if messagebox.askyesno("Preguntas", "¿Calcular P(a < X < b)?"):
            a = simpledialog.askfloat("P(a < X < b)", "Valor de a:", initialvalue=6.0)
            b = simpledialog.askfloat("P(a < X < b)", "Valor de b:", initialvalue=18.0)
            if a is not None and b is not None:
                preguntas.append({"tipo": "probabilidad_entre", "a": a, "b": b})

        if messagebox.askyesno("Preguntas", "¿Calcular P(X > a)?"):
            a = simpledialog.askfloat("P(X > a)", "Valor de a:", initialvalue=12.0)
            if a is not None:
                preguntas.append({"tipo": "probabilidad_mayor_que", "a": a})

        if messagebox.askyesno("Preguntas", "¿Calcular Valor Esperado E[X]?"):
            preguntas.append({"tipo": "valor_esperado"})

        return preguntas

    def formatear_reporte(self, resultados: list[dict], pruebas: list[dict]) -> str:
        dist = self.simulador.distribucion
        lineas = [
            f"=== RESULTADOS - Distribución {dist.nombre} ===",
            f"Parámetros: {dist.parametros_dict()}",
            f"Números uniformes usados: {len(self.simulador.numeros_uniformes)}\n",
            "--- Pruebas Estadísticas U(0,1) ---",
        ]
        for p in pruebas:
            estado = "NO RECHAZADA" if p["no rechazo"] else "RECHAZADA"
            lineas.append(
                f"  • {p['prueba']}: estadístico={p['estadistico']} | crítico={p['valor_critico']} -> {estado}"
            )

        lineas.append("\n--- Resultados de Probabilidad y Esperanza ---")
        for r in resultados:
            sim_txt = f"{r['simulado']:.6f}" if r["simulado"] is not None else "N/A"
            lineas.append(f"{r['pregunta']}:")
            lineas.append(f"  Teórico : {r['teorico']:.6f}")
            lineas.append(f"  Simulado: {sim_txt}\n")

        return "\n".join(lineas)

    def mostrar_ventana_resultados(self, reporte: str) -> None:
        ventana = tk.Toplevel(self.root)
        ventana.title("Resultados de Simulación")
        ventana.geometry("750x550")

        texto = tk.Text(ventana, wrap=tk.WORD)
        texto.insert(tk.END, reporte)
        texto.config(state=tk.DISABLED)
        texto.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        frame_botones = tk.Frame(ventana)
        frame_botones.pack(pady=8)

        def guardar_txt():
            ruta = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Texto", "*.txt")])
            if ruta:
                GestorArchivos.exportar_reporte_txt(reporte, ruta)
                messagebox.showinfo("Guardado", "Reporte exportado correctamente.")

        def guardar_excel():
            ruta = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
            if ruta:
                GestorArchivos.exportar_excel(self.simulador.numeros_uniformes, ruta)
                messagebox.showinfo("Guardado", "Números exportados a Excel.")

        tk.Button(frame_botones, text="Guardar Reporte (.txt)", command=guardar_txt).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Exportar Números (.xlsx)", command=guardar_excel).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Cerrar", command=self.root.destroy).pack(side=tk.LEFT, padx=5)

        ventana.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.root.mainloop()

    def ejecutar(self) -> None:
        if not self.seleccionar_distribucion():
            return
        if not self.configurar_numeros_aleatorios():
            return
        preguntas = self.seleccionar_preguntas()
        if not preguntas:
            messagebox.showwarning("Aviso", "No se seleccionó ninguna pregunta.")
            return

        pruebas = self.simulador.validar_uniformes()
        resultados = self.simulador.resolver_preguntas(preguntas)
        reporte = self.formatear_reporte(resultados, pruebas)
        self.mostrar_ventana_resultados(reporte)


if __name__ == "__main__":
    app = InterfazSimulador()
    app.ejecutar()