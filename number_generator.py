import math
from collections import Counter
from scipy.stats import chi2

#a*x % m
class congruencial_generator:
    def __init__(self,seed, module, multiplicative):
        self.seed = seed
        self.module = module
        self.multiplicative = multiplicative
        self.numbers = []
        self.normalized_numbers = []

    def get_normalized_numbers(self):
        if not self.numbers:
            self.generate_numbers()
        if not self.normalized_numbers:
            self.normalized_numbers = [num / self.module for num in self.numbers]
        return self.normalized_numbers

    def calculate_next_number(self, actual_number):
        return (self.multiplicative*actual_number)%self.module

    def generate_numbers(self):
        first_number = self.calculate_next_number(self.seed)
        actual_number = first_number
        self.numbers.append(actual_number)
        while True:
            actual_number = self.calculate_next_number(actual_number)
            if(actual_number == first_number):
                break
            self.numbers.append(actual_number)
        return self.numbers

    def media_test(self):
        if not self.numbers:
            print("No hay números generados para realizar la prueba de medias.")
            return 
        z_expected = 1.96 #confianza de 95%
        media_obtenida = sum(self.numbers)/len(self.numbers)
        media_esperada = 0.5
        var_obtenida = 1/12
        z_0 = (media_obtenida-media_esperada)*math.sqrt(len(self.numbers))/math.sqrt(var_obtenida)
        z_0 = abs(z_0)
        print("Prueba de medias: ")
        if(z_0 < z_expected):
            print("No rechaza")
        else:
            print("Rechaza")

    def kolmogorov_smirnoff_test(self):
        if not self.numbers:
            print("No hay números generados para realizar la prueba de Kolmogorov-Smirnoff.")
            return
        n = len(self.numbers)
        estadistico = 1.36/math.sqrt(n)
        self.numbers.sort()
        acumulado = []
        for i in range(1,n):
            acumulado_esperado = i/len(self.numbers)
            diferencia_acumulado = acumulado_esperado - self.numbers[i-1]
            acumulado.append(diferencia_acumulado)
        maximo = max(acumulado)
        print("Prueba de Kolmogorov-smirnoff: ")
        if(maximo < estadistico):
            print("No rechaza")
        else:
            print("Rechaza")

    def frequency_test(self):
        if not self.numbers:
            print("No hay números generados para realizar la prueba de frecuencias.")
            return
        N = len(self.numbers)
        intervalos = 5
        f_esperada = N/intervalos
        chisquare_observed=0
        chisquare_expected = chi2.ppf(0.95,intervalos-1)
        for i in range(1,intervalos+1):
            l_inf = (i-1)/intervalos
            l_sup = i/intervalos
            f_observada = 0
            for num in self.numbers:
                if(num < l_sup and num > l_inf):
                    f_observada+=1
            chisquare_observed+=(f_observada-f_esperada)**2/f_esperada
                
        print("Prueba de frecuencias: ")
        if(chisquare_observed < chisquare_expected):
            print("No rechaza")
        else:
            print("Rechaza")

#a*x+c % m
class congruencial_mixto_generator(congruencial_generator):
    def __init__(self, seed, module, multiplicative, additive):
        super().__init__(seed, module, multiplicative)
        self.additive = additive

    def calculate_next_number(self, actual_number):
        return ((self.multiplicative*actual_number)+self.additive)%self.module

#a*x^2+b*x+c % m
class congruencial_cuadratico_generator(congruencial_generator):
    def __init__(self, seed, module, a,b,c):
        super().__init__(seed, module, a)
        self.b = b
        self.c = c

    def calculate_next_number(self, actual_number):
        return (self.a*(self.seed**2)+self.b*self.seed+self.c)%self.module

class bbs_generator(congruencial_generator):
    def __init__(self, seed, p, q):
        super().__init__(seed, p*q, 1)
        self.numbers = []
        self.normalized_numbers = []

    #x^2 % m
    def calculate_next_number(self, actual_number):
        return (actual_number**2)%self.module

#n1 + nk | n2 + nk+1 | n... + nk... 
class additive_generator(congruencial_generator):
    def __init__(self, parameters, k,module):
        super().__init__(parameters[0], module, 1)
        self.parameters = parameters
        self.k = k

    def generate_numbers(self):
        self.numbers = self.parameters
        for i in range(0,self.module-1):
            next_number = (self.numbers[i]+self.numbers[self.k+i])%self.module
            self.numbers.append(next_number)
        return self.numbers
