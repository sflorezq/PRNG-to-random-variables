import number_generator as ng
import stadistic_test as st
import file_loader as fl

#numeros = ng.conguencial_mixto(457,129,17,2053)
generador = ng.congruencial_generator(457,129,17)
print("Numeros generados con congruencial normalizados: " + str(generador.get_normalized_numbers()))
generador.get_normalized_numbers()


numeros = ng.congruencial_mixto_generator(3,65536,47933,7)
print("Numeros generados con congruencial normalizados: " + str(numeros.get_normalized_numbers()))
numeros.get_normalized_numbers()
st.media_test(numeros.get_normalized_numbers())
st.kolmogorov_smirnoff(numeros.get_normalized_numbers())
st.frequency_test(numeros.get_normalized_numbers())
st.poker_test(numeros.get_normalized_numbers())
print()
print(len(numeros.get_normalized_numbers()))