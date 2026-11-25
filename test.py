import number_generator as ng
import stadistic_test as st
import file_loader as fl
import variables_aleatorias as va

#numeros = ng.conguencial_mixto(457,129,17,2053)
generador = ng.congruencial_generator(457,129,17)
print("Numeros generados con congruencial normalizados: " + str(generador.get_normalized_numbers()))
generador.get_normalized_numbers()
generador.media_test()
generador.kolmogorov_smirnoff_test()
generador.frequency_test()


numeros = ng.congruencial_mixto_generator(457,129,17,2053)
print("Numeros generados con congruencial normalizados: " + str(numeros.get_normalized_numbers()))
numeros.get_normalized_numbers()
numeros.media_test()
numeros.kolmogorov_smirnoff_test()
numeros.frequency_test()