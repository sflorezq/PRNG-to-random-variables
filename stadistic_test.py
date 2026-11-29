from collections import Counter
import math
from scipy.stats import chi2


class PruebasEstadisticas:
    @staticmethod
    def test_medias(numeros: list[float]) -> dict:
        n = len(numeros)
        z_critico = 1.96  # Confianza 95%
        media_obtenida = sum(numeros) / n
        z_0 = abs((media_obtenida - 0.5) * math.sqrt(n) / math.sqrt(1 / 12))
        return {
            "prueba": "Prueba de Medias",
            "estadistico": round(z_0, 6),
            "valor_critico": z_critico,
            "no rechazo": z_0 < z_critico,
        }

    @staticmethod
    def test_kolmogorov_smirnov(numeros: list[float]) -> dict:
        n = len(numeros)
        d_critico = 1.36 / math.sqrt(n)
        ordenados = sorted(numeros)
        diferencias = [
            max((i / n) - ordenados[i - 1], ordenados[i - 1] - ((i - 1) / n))
            for i in range(1, n + 1)
        ]
        d_max = max(diferencias)
        return {
            "prueba": "Kolmogorov-Smirnov",
            "estadistico": round(d_max, 6),
            "valor_critico": round(d_critico, 6),
            "no rechazo": d_max < d_critico,
        }

    @staticmethod
    def test_frecuencias(numeros: list[float], intervalos: int = 5) -> dict:
        n = len(numeros)
        f_esperada = n / intervalos
        chi_critico = float(chi2.ppf(0.95, intervalos - 1))
        chi_observado = 0.0

        for i in range(1, intervalos + 1):
            l_inf = (i - 1) / intervalos
            l_sup = i / intervalos
            if i == intervalos:
                f_obs = sum(1 for num in numeros if l_inf <= num <= l_sup)
            else:
                f_obs = sum(1 for num in numeros if l_inf <= num < l_sup)
            chi_observado += ((f_obs - f_esperada) ** 2) / f_esperada

        return {
            "prueba": "Prueba de Frecuencias",
            "estadistico": round(chi_observado, 6),
            "valor_critico": round(chi_critico, 6),
            "no rechazo": chi_observado < chi_critico,
        }

    @staticmethod
    def test_poker(numeros: list[float]) -> dict:
        chi_critico = 12.5916  # 7 categorías, alpha = 0.05
        probabilidades = {
            "Carta Alta": 0.3024,
            "Par": 0.5040,
            "Doble Par": 0.1080,
            "Trío": 0.0720,
            "Full House": 0.0090,
            "Poker": 0.0045,
            "Quintilla": 0.0001,
        }

        def clasificar_mano(num: float) -> str:
            decimales = f"{num:.5f}".split(".")[1][:5]
            rep = sorted(Counter(decimales).values(), reverse=True)
            mapa = {
                (5,): "Quintilla",
                (4, 1): "Poker",
                (3, 2): "Full House",
                (3, 1, 1): "Trío",
                (2, 2, 1): "Doble Par",
                (2, 1, 1, 1): "Par",
            }
            return mapa.get(tuple(rep), "Carta Alta")

        manos = [clasificar_mano(num) for num in numeros]
        observado = Counter(manos)
        n = len(manos)

        chi_observado = sum(
            ((prob * n - observado[cat]) ** 2) / (prob * n)
            for cat, prob in probabilidades.items()
        )

        return {
            "prueba": "Prueba de Póker",
            "estadistico": round(chi_observado, 6),
            "valor_critico": chi_critico,
            "no rechazo": chi_observado < chi_critico,
        }

    @classmethod
    def ejecutar_todas(cls, numeros: list[float]) -> list[dict]:
        return [
            cls.test_medias(numeros),
            cls.test_kolmogorov_smirnov(numeros),
            cls.test_frecuencias(numeros),
            cls.test_poker(numeros),
        ]