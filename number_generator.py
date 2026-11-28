from abc import ABC, abstractmethod


class GeneradorBase(ABC):
    def __init__(self, seed: int, module: int):
        if module <= 0:
            raise ValueError("El módulo debe ser mayor que 0.")
        self.seed = seed
        self.module = module
        self.numbers: list[int] = []
        self.normalized_numbers: list[float] = []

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

#a*x % m
class CongruencialMultiplicativo(GeneradorBase):
    def __init__(self, seed: int, module: int, multiplicative: int):
        super().__init__(seed, module)
        self.multiplicative = multiplicative

    def calculate_next_number(self, actual_number: int) -> int:
        return (self.multiplicative*actual_number)%self.module

#a*x+c % m
class CongruencialMixto(GeneradorBase):
    def __init__(self, seed: int, module: int, multiplicative: int, additive: int):
        super().__init__(seed, module)
        self.multiplicative = multiplicative
        self.additive = additive

    def calculate_next_number(self, actual_number: int) -> int:
        return ((self.multiplicative*actual_number)+self.additive)%self.module

#a*x^2+b*x+c % m
class CongruencialCuadratico(GeneradorBase):
    def __init__(self, seed: int, module: int, a: int, b: int, c: int):
        super().__init__(seed, module)
        self.a = a
        self.b = b
        self.c = c

    def calculate_next_number(self, actual_number: int) -> int:
        return (self.a*(actual_number**2)+self.b*actual_number+self.c)%self.module

class BlumBlumShub(GeneradorBase):
    def __init__(self, seed: int, p: int, q: int):
        super().__init__(seed, p*q)
        self.p = p
        self.q = q

    #x^2 % m
    def calculate_next_number(self, actual_number: int) -> int:
        return (actual_number**2)%self.module

#n1 + nk | n2 + nk+1 | n... + nk... 
class AdditiveGenerator(GeneradorBase):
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