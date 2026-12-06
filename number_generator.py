from abc import ABC, abstractmethod

class GeneradorBase(ABC):
    def __init__(self, seed: int):
        self.seed = seed
        self.numbers: list[int] = []
        self.normalized_numbers: list[float] = []

    @abstractmethod
    def generate_numbers(self, max_elements: int = 10000) -> list[int]:
        pass

    @abstractmethod
    def get_normalized_numbers(self, cantidad: int | None = None) -> list[float]:
        pass

    @abstractmethod
    def calcular_periodo(self, max_iteraciones: int = 1_000_000) -> dict:
        pass


class GeneradorModular(GeneradorBase, ABC):
    """Base para algoritmos basados en aritmética modular (x_n % m)."""
    def __init__(self, seed: int, module: int):
        if module <= 0:
            raise ValueError("El módulo debe ser mayor que 0.")
        super().__init__(seed)
        self.module = module

    @abstractmethod
    def calculate_next_number(self, actual_number: int) -> int:
        pass

    def generate_numbers(self, max_elements: int = 10000) -> list[int]:
        self.numbers = []
        visitados = set()
        actual_number = self.calculate_next_number(self.seed)

        while actual_number not in visitados and len(self.numbers) < max_elements:
            visitados.add(actual_number)
            self.numbers.append(actual_number)
            actual_number = self.calculate_next_number(actual_number)

        return self.numbers
    
    def get_normalized_numbers(self, cantidad: int | None = None) -> list[float]:
        if not self.numbers:
            self.generate_numbers(max_elements=cantidad or 10000)
        if not self.normalized_numbers:
            self.normalized_numbers = [num / self.module for num in self.numbers]
        return self.normalized_numbers[:cantidad] if cantidad else self.normalized_numbers

    def calcular_periodo(self, max_iteraciones: int = 1_000_000) -> dict:
        visitados: dict[int, int] = {}
        actual = self.calculate_next_number(self.seed)
        paso = 0

        while actual not in visitados and paso < max_iteraciones:
            visitados[actual] = paso
            actual = self.calculate_next_number(actual)
            paso += 1

        if actual in visitados:
            inicio_ciclo = visitados[actual]
            return {
                "periodo": paso - inicio_ciclo,
                "cola_transitoria": inicio_ciclo,
                "periodo_completo": (paso - inicio_ciclo) == self.module,
                "limite_alcanzado": False,
            }

        return {
            "periodo": paso,
            "cola_transitoria": None,
            "periodo_completo": False,
            "limite_alcanzado": True,
        }

#a*x % m
class CongruencialMultiplicativo(GeneradorModular):
    def __init__(self, seed: int, module: int, multiplicative: int):
        super().__init__(seed, module)
        self.multiplicative = multiplicative

    def calculate_next_number(self, actual_number: int) -> int:
        return (self.multiplicative*actual_number)%self.module

#a*x+c % m
class CongruencialMixto(GeneradorModular):
    def __init__(self, seed: int, module: int, multiplicative: int, additive: int):
        super().__init__(seed, module)
        self.multiplicative = multiplicative
        self.additive = additive

    def calculate_next_number(self, actual_number: int) -> int:
        return ((self.multiplicative*actual_number)+self.additive)%self.module

#a*x^2+b*x+c % m
class CongruencialCuadratico(GeneradorModular):
    def __init__(self, seed: int, module: int, a: int, b: int, c: int):
        super().__init__(seed, module)
        self.a = a
        self.b = b
        self.c = c

    def calculate_next_number(self, actual_number: int) -> int:
        return (self.a*(actual_number**2)+self.b*actual_number+self.c)%self.module

class BlumBlumShub(GeneradorModular):
    def __init__(self, seed: int, p: int, q: int):
        super().__init__(seed, p*q)
        self.p = p
        self.q = q

    #x^2 % m
    def calculate_next_number(self, actual_number: int) -> int:
        return (actual_number**2)%self.module

#n1 + nk | n2 + nk+1 | n... + nk... 
class AdditiveGenerator(GeneradorModular):
    def __init__(self, parameters: list[int], module: int, k: int):
        super().__init__(parameters[0], module)
        self.parameters = list(parameters)
        self.k = k

    def calculate_next_number(self, actual_number: int) -> int:
        return actual_number % self.module

    def generate_numbers(self, max_elements: int = 10000) -> list[int]:
        self.numbers = list(self.parameters)
        limite = min(self.module - 1, max_elements)
        for i in range(limite):
            next_number = (self.numbers[i] + self.numbers[self.k + i]) % self.module
            self.numbers.append(next_number)
        return self.numbers

class CuadradosMedios(GeneradorBase):
    def __init__(self, seed: int):
        super().__init__(seed)
        self.digitos = len(str(abs(seed)))
        if self.digitos < 2:
            raise ValueError("La semilla debe tener al menos 2 dígitos.")
        self.escala = 10 ** self.digitos

    def _siguiente_valor(self, actual: int) -> int:
        cuadrado_str = str(actual ** 2).zfill(2 * self.digitos)
        inicio = (len(cuadrado_str) - self.digitos) // 2
        return int(cuadrado_str[inicio : inicio + self.digitos])

    def generate_numbers(self, max_elements: int = 10000) -> list[int]:
        visitados = set()
        actual = self._siguiente_valor(self.seed)

        # En cuadrados medios el ciclo suele degenerar a 0, por lo que actual == 0 detiene la serie
        while actual != 0 and actual not in visitados and len(self.numbers) < max_elements:
            visitados.add(actual)
            self.numbers.append(actual)
            actual = self._siguiente_valor(actual)

        return self.numbers

    def get_normalized_numbers(self, cantidad: int | None = None) -> list[float]:
        if not self.numbers:
            self.generate_numbers(max_elements=cantidad or 10000)
        if not self.normalized_numbers:
            self.normalized_numbers = [num / self.escala for num in self.numbers]
        return self.normalized_numbers[:cantidad] if cantidad else self.normalized_numbers

    def calcular_periodo(self, max_iteraciones: int = 1_000_000) -> dict:
        visitados: dict[int, int] = {}
        actual = self._siguiente_valor(self.seed)
        paso = 0

        while actual not in visitados and paso < max_iteraciones:
            visitados[actual] = paso
            actual = self._siguiente_valor(actual)
            paso += 1

        inicio_ciclo = visitados.get(actual, paso)
        return {
            "periodo": paso - inicio_ciclo,
            "cola_transitoria": inicio_ciclo,
            "degenerado_a_cero": actual == 0,
            "limite_alcanzado": paso >= max_iteraciones,
        }