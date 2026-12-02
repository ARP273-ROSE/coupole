"""Vérification SageMath du chiffre cité dans le manuel : un écart température − point de rosée de 2 °C correspond à
quelle humidité relative ?  Formule de Magnus (constantes d'Alduchov et Eskridge 1996 : a = 17,625, b = 243,04 °C),
HR = exp(a·Td/(b+Td)) / exp(a·T/(b+T)).

Usage : docker exec -i sagemath sage -python - < outils/verif_meteo/rosee_sage.py
"""
from sage.all import RealField, exp

R = RealField(80)
a, b = R('17.625'), R('243.04')


def hr(t, td):
    return 100 * exp(a * td / (b + td)) / exp(a * t / (b + t))


for t in (0, 5, 10, 15, 20):
    print('T = %2d °C, Td = T − 2 : HR = %.2f %%' % (t, hr(R(t), R(t - 2))))
