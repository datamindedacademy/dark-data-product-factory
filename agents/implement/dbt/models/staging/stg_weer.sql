select datum::date as datum, neerslag_mm, temperatuur_gem_c
from read_csv('data/weer.csv')
