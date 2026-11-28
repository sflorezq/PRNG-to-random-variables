from abc import ABC, abstractmethod
import math
from scipy.stats import binom, gamma, poisson


class Distribucion(ABC):
    nombre: str = "Base"

    @abstractmethod
    def parametros_dict(self) -> dict:
        pass

    @abstractmethod
    def probabilidad_menor_que(self, a: float) -> float:
        pass

    @abstractmethod
    def probabilidad_entre(self, a: float, b: float) -> float:
        pass

    @abstractmethod
    def probabilidad_mayor_que(self, a: float) -> float:
        pass

    @abstractmethod
    def valor_esperado(self) -> float:
        pass

    @abstractmethod
    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        pass


class Exponencial(Distribucion):
    nombre = "Exponencial"

    def __init__(self, media: float):
        if media <= 0:
            raise ValueError("La media debe ser mayor que 0.")
        self.media = media
        self.lam = 1.0 / media

    def parametros_dict(self) -> dict:
        return {"media": self.media}

    def probabilidad_menor_que(self, a: float) -> float:
        return 0.0 if a <= 0 else 1.0 - math.exp(-self.lam * a)

    def probabilidad_entre(self, a: float, b: float) -> float:
        return max(0.0, self.probabilidad_menor_que(b) - self.probabilidad_menor_que(a))

    def probabilidad_mayor_que(self, a: float) -> float:
        return 1.0 if a <= 0 else math.exp(-self.lam * a)

    def valor_esperado(self) -> float:
        return self.media

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        return [-self.media * math.log(max(u, 1e-12)) for u in numeros_u]


class Uniforme(Distribucion):
    nombre = "Uniforme"

    def __init__(self, a: float, b: float):
        if a >= b:
            raise ValueError("El límite inferior 'a' debe ser menor que 'b'.")
        self.a = a
        self.b = b

    def parametros_dict(self) -> dict:
        return {"a": self.a, "b": self.b}

    def probabilidad_menor_que(self, x: float) -> float:
        if x <= self.a:
            return 0.0
        if x >= self.b:
            return 1.0
        return (x - self.a) / (self.b - self.a)

    def probabilidad_entre(self, x1: float, x2: float) -> float:
        low = max(self.a, x1)
        high = min(self.b, x2)
        return 0.0 if low >= high else (high - low) / (self.b - self.a)

    def probabilidad_mayor_que(self, x: float) -> float:
        return 1.0 - self.probabilidad_menor_que(x)

    def valor_esperado(self) -> float:
        return (self.a + self.b) / 2.0

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        return [self.a + (self.b - self.a) * u for u in numeros_u]


class Normal(Distribucion):
    nombre = "Normal"

    def __init__(self, mu: float, sigma: float, metodo: str = "box_muller"):
        if sigma <= 0:
            raise ValueError("La desviación estándar debe ser mayor que 0.")
        self.mu = mu
        self.sigma = sigma
        self.metodo = metodo

    def parametros_dict(self) -> dict:
        return {"mu": self.mu, "sigma": self.sigma, "metodo": self.metodo}

    def _cdf(self, x: float) -> float:
        z = (x - self.mu) / self.sigma
        return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

    def probabilidad_menor_que(self, a: float) -> float:
        return self._cdf(a)

    def probabilidad_entre(self, a: float, b: float) -> float:
        return max(0.0, self._cdf(b) - self._cdf(a))

    def probabilidad_mayor_que(self, a: float) -> float:
        return 1.0 - self._cdf(a)

    def valor_esperado(self) -> float:
        return self.mu

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        muestras = []
        if self.metodo == "12_numeros":
            for i in range(0, len(numeros_u) - 11, 12):
                z = sum(numeros_u[i : i + 12]) - 6.0
                muestras.append(self.mu + self.sigma * z)
        else:
            for i in range(0, len(numeros_u) - 1, 2):
                u1 = max(numeros_u[i], 1e-12)
                u2 = numeros_u[i + 1]
                r = math.sqrt(-2.0 * math.log(u1))
                z1 = r * math.cos(2.0 * math.pi * u2)
                z2 = r * math.sin(2.0 * math.pi * u2)
                muestras.append(self.mu + self.sigma * z1)
                muestras.append(self.mu + self.sigma * z2)
        return muestras


class Erlang(Distribucion):
    nombre = "Erlang"

    def __init__(self, k: int, media: float):
        if k <= 0 or media <= 0:
            raise ValueError("Tanto 'k' como 'media' deben ser mayores que 0.")
        self.k = k
        self.media = media
        self.escala = media / k

    def parametros_dict(self) -> dict:
        return {"k": self.k, "media": self.media}

    def probabilidad_menor_que(self, a: float) -> float:
        return 0.0 if a <= 0 else float(gamma.cdf(a, a=self.k, scale=self.escala))

    def probabilidad_entre(self, a: float, b: float) -> float:
        return max(0.0, self.probabilidad_menor_que(b) - self.probabilidad_menor_que(a))

    def probabilidad_mayor_que(self, a: float) -> float:
        return 1.0 - self.probabilidad_menor_que(a)

    def valor_esperado(self) -> float:
        return self.media

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        muestras = []
        for i in range(0, len(numeros_u) - self.k + 1, self.k):
            producto = 1.0
            for u in numeros_u[i : i + self.k]:
                producto *= max(u, 1e-12)
            muestras.append(-self.escala * math.log(producto))
        return muestras


class Poisson(Distribucion):
    nombre = "Poisson"

    def __init__(self, lam: float):
        if lam <= 0:
            raise ValueError("La tasa λ debe ser mayor que 0.")
        self.lam = lam

    def parametros_dict(self) -> dict:
        return {"lambda": self.lam}

    def probabilidad_menor_que(self, a: float) -> float:
        k_max = math.ceil(a) - 1
        return 0.0 if k_max < 0 else float(poisson.cdf(k_max, mu=self.lam))

    def probabilidad_entre(self, a: float, b: float) -> float:
        return max(0.0, self.probabilidad_menor_que(b) - float(poisson.cdf(math.floor(a), mu=self.lam)))

    def probabilidad_mayor_que(self, a: float) -> float:
        return 1.0 - float(poisson.cdf(math.floor(a), mu=self.lam))

    def valor_esperado(self) -> float:
        return self.lam

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        return [float(poisson.ppf(min(max(u, 1e-12), 1 - 1e-12), mu=self.lam)) for u in numeros_u]


class Binomial(Distribucion):
    nombre = "Binomial"

    def __init__(self, n: int, p: float):
        if n <= 0 or not (0 <= p <= 1):
            raise ValueError("n debe ser > 0 y p debe estar en [0, 1].")
        self.n = n
        self.p = p

    def parametros_dict(self) -> dict:
        return {"n": self.n, "p": self.p}

    def probabilidad_menor_que(self, a: float) -> float:
        k_max = math.ceil(a) - 1
        return 0.0 if k_max < 0 else float(binom.cdf(k_max, n=self.n, p=self.p))

    def probabilidad_entre(self, a: float, b: float) -> float:
        return max(0.0, self.probabilidad_menor_que(b) - float(binom.cdf(math.floor(a), n=self.n, p=self.p)))

    def probabilidad_mayor_que(self, a: float) -> float:
        return 1.0 - float(binom.cdf(math.floor(a), n=self.n, p=self.p))

    def valor_esperado(self) -> float:
        return self.n * self.p

    def generar_muestras(self, numeros_u: list[float]) -> list[float]:
        muestras = []
        for i in range(0, len(numeros_u) - self.n + 1, self.n):
            exitos = sum(1 for u in numeros_u[i : i + self.n] if u < self.p)
            muestras.append(float(exitos))
        return muestras