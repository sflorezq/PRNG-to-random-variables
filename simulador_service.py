from distribuciones import Distribucion
from number_generator import GeneradorBase
from stadistic_test import PruebasEstadisticas


class SimuladorService:
    def __init__(self, generador: GeneradorBase | None = None):
        self.generador = generador
        self.distribucion: Distribucion | None = None
        self.numeros_uniformes: list[float] = []

    def generar_uniformes(self, cantidad: int) -> list[float]:
        if not self.generador:
            raise RuntimeError("No hay un generador configurado.")
        self.numeros_uniformes = self.generador.get_normalized_numbers(cantidad)
        return self.numeros_uniformes

    def establecer_uniformes(self, numeros: list[float]) -> None:
        self.numeros_uniformes = numeros

    def validar_uniformes(self) -> list[dict]:
        if not self.numeros_uniformes:
            return []
        return PruebasEstadisticas.ejecutar_todas(self.numeros_uniformes)

    def resolver_preguntas(self, preguntas: list[dict]) -> list[dict]:
        if not self.distribucion:
            raise RuntimeError("No se ha seleccionado ninguna distribución.")

        muestras = (
            self.distribucion.generar_muestras(self.numeros_uniformes)
            if self.numeros_uniformes
            else []
        )
        resultados = []

        for p in preguntas:
            tipo = p["tipo"]
            if tipo == "probabilidad_menor_que":
                a = p["a"]
                teorico = self.distribucion.probabilidad_menor_que(a)
                simulado = (
                    sum(1 for x in muestras if x < a) / len(muestras) if muestras else None
                )
                resultados.append({
                    "pregunta": f"P(X < {a})",
                    "teorico": teorico,
                    "simulado": simulado,
                })

            elif tipo == "probabilidad_entre":
                a, b = p["a"], p["b"]
                teorico = self.distribucion.probabilidad_entre(a, b)
                simulado = (
                    sum(1 for x in muestras if a < x < b) / len(muestras) if muestras else None
                )
                resultados.append({
                    "pregunta": f"P({a} < X < {b})",
                    "teorico": teorico,
                    "simulado": simulado,
                })

            elif tipo == "probabilidad_mayor_que":
                a = p["a"]
                teorico = self.distribucion.probabilidad_mayor_que(a)
                simulado = (
                    sum(1 for x in muestras if x > a) / len(muestras) if muestras else None
                )
                resultados.append({
                    "pregunta": f"P(X > {a})",
                    "teorico": teorico,
                    "simulado": simulado,
                })

            elif tipo == "valor_esperado":
                teorico = self.distribucion.valor_esperado()
                simulado = sum(muestras) / len(muestras) if muestras else None
                resultados.append({
                    "pregunta": "E[X]",
                    "teorico": teorico,
                    "simulado": simulado,
                })

        return resultados