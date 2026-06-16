
#MANEJO DE LISTAS

a = [1,2,3,4,5,6]
b = ['a','b','c', 'd']

# CREAR UNA NUEBVA LISTA EN BASE A OTRA
c = list(map(lambda i: i+1, a))
print(c)

#CREAR UNA NUEVA LISTA FILTRANDO OTRA YA CREADA
filteredList = list(filter(lambda e: e>4, a))
print(filteredList)

#FILTRAR REPETIDOS DE UNA LISTA

repetida = [1,1,1,1,2,43,5,3,1]
sinRepetir = list(set(repetida))
print(sinRepetir)
