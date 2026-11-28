# Auditoría de la aplicación

Fecha: 2026-11-28 15:25 · Python 3.13.18 · streamlit 1.67.0 · plotly 7.2.0 · pandas 3.0.5

Ejecute `python scripts/auditoria.py` tras instalar `requirements.txt` para repetirla en su entorno: con Plotly instalado, la prueba de páginas valida además cada figura contra el esquema de Plotly.

**374 de 375 verificaciones superadas** · 0 fallidas · 1 pendientes.

| Grupo | Verificaciones | Superadas | Fallidas | Pendientes |
|---|---|---|---|---|
| Datos | 18 | 18 | 0 | 0 |
| Artículo | 142 | 142 | 0 | 0 |
| Identidades | 47 | 47 | 0 | 0 |
| Departamental | 8 | 8 | 0 | 0 |
| Simulador | 19 | 19 | 0 | 0 |
| Asistente | 23 | 23 | 0 | 0 |
| Mapa | 22 | 21 | 0 | 1 |
| Diseño | 8 | 8 | 0 | 0 |
| Páginas | 8 | 8 | 0 | 0 |
| Código | 80 | 80 | 0 | 0 |

## Detalle

| Grupo | Verificación | Obtenido | Esperado | Estado |
|---|---|---|---|---|
| Datos | Columnas de indicadores | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de indicadores | 0 | 0 | Superada |
| Datos | Columnas de zona y sexo | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de zona y sexo | 0 | 0 | Superada |
| Datos | Columnas de disimilitud | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de disimilitud | 0 | 0 | Superada |
| Datos | Columnas de Oaxaca-Blinder | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de Oaxaca-Blinder | 0 | 0 | Superada |
| Datos | Columnas de validación DANE | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de validación DANE | 0 | 0 | Superada |
| Datos | Columnas de departamental | completas | completas | Superada |
| Datos | Sin vacíos en columnas clave de departamental | 0 | 0 | Superada |
| Datos | Indicadores: 2 territorios × 5 años | 10 | 10 | Superada |
| Datos | Oaxaca-Blinder: 2 modelos × 2 especificaciones | 4 | 4 | Superada |
| Datos | Departamental 2022: 33 entidades | 33 | 33 | Superada |
| Datos | Códigos DANE únicos de dos dígitos |  |  | Superada |
| Datos | 24 entidades con publicación anual del DANE | 24 | 24 | Superada |
| Datos | Corpus del asistente en dos idiomas | 278 | > 200 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · TGP | 69.92 | 69.92 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · TO | 64.17 | 64.17 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · LU1 | 8.22 | 8.22 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · LU2 | 18.0 | 18.0 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · LU3 | 16.5 | 16.5 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · LU4 | 25.4 | 25.4 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2021 · Latencia | 70.57 | 70.57 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · TGP | 74.84 | 74.84 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · TO | 70.24 | 70.24 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · LU1 | 6.14 | 6.14 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · LU2 | 19.63 | 19.63 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · LU3 | 12.85 | 12.85 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · LU4 | 25.37 | 25.37 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2022 · Latencia | 77.51 | 77.51 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · TGP | 76.43 | 76.43 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · TO | 71.05 | 71.05 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · LU1 | 7.05 | 7.05 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · LU2 | 19.4 | 19.4 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · LU3 | 13.17 | 13.17 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · LU4 | 24.7 | 24.7 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2023 · Latencia | 73.34 | 73.34 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · TGP | 75.7 | 75.7 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · TO | 70.78 | 70.78 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · LU1 | 6.5 | 6.5 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · LU2 | 21.56 | 21.56 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · LU3 | 13.0 | 13.0 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · LU4 | 27.02 | 27.02 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2024 · Latencia | 77.63 | 77.63 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · TGP | 74.09 | 74.09 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · TO | 69.62 | 69.62 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · LU1 | 6.03 | 6.03 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · LU2 | 18.34 | 18.34 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · LU3 | 11.89 | 11.89 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · LU4 | 23.43 | 23.43 ± 0.005 | Superada |
| Artículo | Tabla 4 · Nariño 2025 · Latencia | 75.87 | 75.87 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · TGP | 64.78 | 64.78 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · TO | 55.86 | 55.86 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · LU1 | 13.76 | 13.76 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · LU2 | 20.82 | 20.82 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · LU3 | 21.37 | 21.37 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · LU4 | 27.81 | 27.81 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2021 · Latencia | 54.88 | 54.88 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · TGP | 63.63 | 63.63 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · TO | 56.5 | 56.5 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · LU1 | 11.21 | 11.21 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · LU2 | 17.3 | 17.3 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · LU3 | 16.84 | 16.84 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · LU4 | 22.54 | 22.54 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2022 · Latencia | 53.42 | 53.42 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · TGP | 64.14 | 64.14 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · TO | 57.62 | 57.62 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · LU1 | 10.16 | 10.16 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · LU2 | 15.97 | 15.97 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · LU3 | 15.87 | 15.87 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · LU4 | 21.31 | 21.31 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2023 · Latencia | 55.37 | 55.37 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · TGP | 63.91 | 63.91 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · TO | 57.42 | 57.42 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · LU1 | 10.16 | 10.16 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · LU2 | 15.86 | 15.86 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · LU3 | 15.32 | 15.32 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · LU4 | 20.69 | 20.69 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2024 · Latencia | 53.72 | 53.72 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · TGP | 64.3 | 64.3 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · TO | 58.58 | 58.58 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · LU1 | 8.89 | 8.89 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · LU2 | 14.41 | 14.41 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · LU3 | 13.94 | 13.94 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · LU4 | 19.15 | 19.15 ± 0.005 | Superada |
| Artículo | Tabla 4 · Colombia 2025 · Latencia | 56.14 | 56.14 ± 0.005 | Superada |
| Artículo | LU4 estricta Nariño 2025 (7.4) | 18.48 | 18.5 ± 0.05 | Superada |
| Artículo | LU4 estricta Colombia 2025 (7.4) | 14.6 | 14.6 ± 0.05 | Superada |
| Artículo | Latencia estricta Nariño 2025 (7.4) | 67.43 | 67 ± 0.5 | Superada |
| Artículo | Latencia estricta Colombia 2025 (7.4) | 39.21 | 39 ± 0.5 | Superada |
| Artículo | Latencia Nariño 2022–2025, mínimo (7.3) | 73.34 | 73 ± 0.5 | Superada |
| Artículo | Latencia Nariño 2022–2025, máximo (7.3) | 77.63 | 78 ± 0.5 | Superada |
| Artículo | Latencia Colombia 2022–2025, mínimo (7.3) | 53.42 | 53 ± 0.5 | Superada |
| Artículo | Latencia Colombia 2022–2025, máximo (7.3) | 56.14 | 56 ± 0.5 | Superada |
| Artículo | Razón L/(1−L) Nariño, mínimo (7.3) | 2.7509 | 2.75 ± 0.005 | Superada |
| Artículo | Razón L/(1−L) Nariño, máximo (7.3) | 3.4703 | 3.47 ± 0.005 | Superada |
| Artículo | Razón L/(1−L) Colombia, mínimo (7.3) | 1.1468 | 1.15 ± 0.005 | Superada |
| Artículo | Razón L/(1−L) Colombia, máximo (7.3) | 1.28 | 1.28 ± 0.005 | Superada |
| Artículo | Brecha LU1 de menor magnitud (7.3) | -2.86 | -2.86 ± 0.005 | Superada |
| Artículo | Brecha LU1 de mayor magnitud (7.3) | -5.54 | -5.54 ± 0.005 | Superada |
| Artículo | Brecha LU4 mínima desde 2022 (7.3) | 2.83 | 2.83 ± 0.005 | Superada |
| Artículo | Brecha LU4 máxima (7.3) | 6.33 | 6.33 ± 0.005 | Superada |
| Artículo | Año de la brecha LU4 máxima (7.3) | 2024.0 | 2024 ± 0 | Superada |
| Artículo | Composición Colombia D, mínimo (7.5) | 43.86 | 44 ± 0.5 | Superada |
| Artículo | Composición Colombia D, máximo (7.5) | 46.58 | 47 ± 0.5 | Superada |
| Artículo | Composición Colombia SIH, mínimo (7.5) | 25.31 | 25 ± 0.5 | Superada |
| Artículo | Composición Colombia SIH, máximo (7.5) | 27.2 | 27 ± 0.5 | Superada |
| Artículo | Composición Nariño SIH, mínimo (7.5) | 46.69 | 47 ± 0.5 | Superada |
| Artículo | Composición Nariño SIH, máximo (7.5) | 51.87 | 52 ± 0.5 | Superada |
| Artículo | Composición Nariño D, mínimo (7.5) | 22.37 | 22 ± 0.5 | Superada |
| Artículo | Composición Nariño D, máximo (7.5) | 26.66 | 27 ± 0.5 | Superada |
| Artículo | Composición FTP, mínimo (7.5) | 25.75 | 26 ± 0.5 | Superada |
| Artículo | Composición FTP, máximo (7.5) | 29.84 | 30 ± 0.5 | Superada |
| Artículo | Subutilizados Nariño 2025 (7.2) | 241864.0 | 241864 ± 1 | Superada |
| Artículo | PET Nariño 2025 (7.2) | 1306384.0 | 1306384 ± 1 | Superada |
| Artículo | Tabla 6 · rural Nariño LU1 | 3.3 | 3.3 ± 0.05 | Superada |
| Artículo | Tabla 6 · rural Colombia LU1 | 7.4 | 7.4 ± 0.05 | Superada |
| Artículo | Tabla 6 · rural Nariño LU4 | 23.2 | 23.2 ± 0.05 | Superada |
| Artículo | Tabla 6 · rural Nariño latencia | 86.6 | 86.6 ± 0.05 | Superada |
| Artículo | Tabla 6 · cabecera Nariño latencia | 64.4 | 64.4 ± 0.05 | Superada |
| Artículo | Tabla 6 · cabecera Nariño LU1 | 10.6 | 10.6 ± 0.05 | Superada |
| Artículo | Tabla 6 · hombres Nariño TGP | 85.3 | 85.3 ± 0.05 | Superada |
| Artículo | Tabla 6 · hombres Nariño LU4 | 18.3 | 18.3 ± 0.05 | Superada |
| Artículo | Tabla 6 · mujeres Nariño TGP | 66.0 | 66.0 ± 0.05 | Superada |
| Artículo | Tabla 6 · mujeres Nariño LU4 | 32.5 | 32.5 ± 0.05 | Superada |
| Artículo | Mujeres − hombres LU4 Nariño (7.6) | 14.2 | 14.2 ± 0.05 | Superada |
| Artículo | Mujeres Nariño − Colombia LU4 (7.6) | 4.8 | 4.8 ± 0.05 | Superada |
| Artículo | Tabla 7 · A media Nariño | 25.1381 | 25.14 ± 0.005 | Superada |
| Artículo | Tabla 7 · A media resto | 20.7361 | 20.74 ± 0.005 | Superada |
| Artículo | Tabla 7 · A diferencia | 4.402 | 4.4 ± 0.005 | Superada |
| Artículo | Tabla 7 · A explicado | 1.6854 | 1.69 ± 0.005 | Superada |
| Artículo | Tabla 7 · A explicado (%) | 38.2871 | 38.3 ± 0.05 | Superada |
| Artículo | Tabla 7 · A no explicado | 2.7166 | 2.72 ± 0.005 | Superada |
| Artículo | Tabla 7 · A escolaridad | 0.8636 | 0.86 ± 0.005 | Superada |
| Artículo | Tabla 7 · A sexo | 0.5043 | 0.5 ± 0.005 | Superada |
| Artículo | Tabla 7 · A edad | 0.2287 | 0.23 ± 0.005 | Superada |
| Artículo | Tabla 7 · A zona | 0.0704 | 0.07 ± 0.005 | Superada |
| Artículo | Tabla 7 · B media Nariño | 14.219 | 14.22 ± 0.005 | Superada |
| Artículo | Tabla 7 · B media resto | 6.1023 | 6.1 ± 0.005 | Superada |
| Artículo | Tabla 7 · B diferencia | 8.1166 | 8.12 ± 0.005 | Superada |
| Artículo | Tabla 7 · B explicado | 2.2604 | 2.26 ± 0.005 | Superada |
| Artículo | Tabla 7 · B explicado (%) | 27.8491 | 27.8 ± 0.05 | Superada |
| Artículo | Tabla 7 · B no explicado | 5.8562 | 5.86 ± 0.005 | Superada |
| Artículo | Tabla 7 · B informalidad | 1.8702 | 1.87 ± 0.005 | Superada |
| Artículo | Tabla 7 · B posición | 0.6224 | 0.62 ± 0.005 | Superada |
| Artículo | Tabla 7 · B rama | -0.1973 | -0.2 ± 0.005 | Superada |
| Artículo | Tabla 7 · B escolaridad | -0.2295 | -0.23 ± 0.005 | Superada |
| Artículo | Tabla 7 · A lineal explicado (%) | 37.0809 | 37.1 ± 0.05 | Superada |
| Artículo | Tabla 7 · B lineal explicado (%) | 28.9136 | 28.9 ± 0.05 | Superada |
| Artículo | Tabla 7 · A lineal explicado (pp) | 1.6323 | 1.63 ± 0.005 | Superada |
| Artículo | Tabla 7 · B lineal explicado (pp) | 2.3468 | 2.35 ± 0.005 | Superada |
| Artículo | Validación DANE · desviación máxima de LU1 (7.1) | 0.15 | 0.15 ± 0.005 | Superada |
| Artículo | Figura 3b · ocupados · Sexo | 0.03 | 0.03 ± 0.001 | Superada |
| Artículo | Figura 3b · ocupados · Edad | 0.06 | 0.06 ± 0.001 | Superada |
| Artículo | Figura 3b · ocupados · Escolaridad | 0.21 | 0.21 ± 0.001 | Superada |
| Artículo | Figura 3b · ocupados · Rama de actividad | 0.28 | 0.28 ± 0.001 | Superada |
| Artículo | Figura 3b · ocupados · Informalidad (pensión) | 0.26 | 0.26 ± 0.001 | Superada |
| Artículo | Figura 3b · ocupados · Posición ocupacional | 0.23 | 0.23 ± 0.001 | Superada |
| Identidades | Jerarquía LU · Nariño 2021 |  |  | Superada |
| Identidades | Composición suma 100 · Nariño 2021 | 100.0 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Nariño 2021 | 29.43 | 29.430000000000007 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Nariño 2022 |  |  | Superada |
| Identidades | Composición suma 100 · Nariño 2022 | 100.01 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Nariño 2022 | 22.49 | 22.489999999999995 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Nariño 2023 |  |  | Superada |
| Identidades | Composición suma 100 · Nariño 2023 | 100.01 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Nariño 2023 | 26.66 | 26.659999999999997 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Nariño 2024 |  |  | Superada |
| Identidades | Composición suma 100 · Nariño 2024 | 99.99 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Nariño 2024 | 22.37 | 22.370000000000005 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Nariño 2025 |  |  | Superada |
| Identidades | Composición suma 100 · Nariño 2025 | 99.99 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Nariño 2025 | 24.13 | 24.129999999999995 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Colombia 2021 |  |  | Superada |
| Identidades | Composición suma 100 · Colombia 2021 | 100.0 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Colombia 2021 | 45.12 | 45.12 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Colombia 2022 |  |  | Superada |
| Identidades | Composición suma 100 · Colombia 2022 | 100.0 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Colombia 2022 | 46.58 | 46.58 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Colombia 2023 |  |  | Superada |
| Identidades | Composición suma 100 · Colombia 2023 | 100.0 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Colombia 2023 | 44.63 | 44.63 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Colombia 2024 |  |  | Superada |
| Identidades | Composición suma 100 · Colombia 2024 | 100.01 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Colombia 2024 | 46.28 | 46.28 ± 0.02 | Superada |
| Identidades | Jerarquía LU · Colombia 2025 |  |  | Superada |
| Identidades | Composición suma 100 · Colombia 2025 | 100.0 | 100 ± 0.05 | Superada |
| Identidades | Participación de D = 100 − latencia · Colombia 2025 | 43.86 | 43.86 ± 0.02 | Superada |
| Identidades | Explicado + no explicado = diferencia · A logit | 4.402 | 4.402 ± 0.01 | Superada |
| Identidades | Diferencia = media Nariño − media resto · A logit | 4.402 | 4.402 ± 0.01 | Superada |
| Identidades | Suma del detalle = explicado · A logit | 1.6854 | 1.6854 ± 0.02 | Superada |
| Identidades | Explicado + no explicado = diferencia · A MLP | 4.402 | 4.402 ± 0.01 | Superada |
| Identidades | Diferencia = media Nariño − media resto · A MLP | 4.402 | 4.402 ± 0.01 | Superada |
| Identidades | Suma del detalle = explicado · A MLP | 1.6322 | 1.6323 ± 0.02 | Superada |
| Identidades | Explicado + no explicado = diferencia · B logit | 8.1166 | 8.1166 ± 0.01 | Superada |
| Identidades | Diferencia = media Nariño − media resto · B logit | 8.1167 | 8.1166 ± 0.01 | Superada |
| Identidades | Suma del detalle = explicado · B logit | 2.2604 | 2.2604 ± 0.02 | Superada |
| Identidades | Explicado + no explicado = diferencia · B MLP | 8.1166 | 8.1166 ± 0.01 | Superada |
| Identidades | Diferencia = media Nariño − media resto · B MLP | 8.1167 | 8.1166 ± 0.01 | Superada |
| Identidades | Suma del detalle = explicado · B MLP | 2.3469 | 2.3468 ± 0.02 | Superada |
| Identidades | Brecha LU4 = Nariño − Colombia · 2021 | -2.41 | -2.41 ± 0.006 | Superada |
| Identidades | Brecha LU4 = Nariño − Colombia · 2022 | 2.83 | 2.830000000000002 ± 0.006 | Superada |
| Identidades | Brecha LU4 = Nariño − Colombia · 2023 | 3.39 | 3.3900000000000006 ± 0.006 | Superada |
| Identidades | Brecha LU4 = Nariño − Colombia · 2024 | 6.33 | 6.329999999999998 ± 0.006 | Superada |
| Identidades | Brecha LU4 = Nariño − Colombia · 2025 | 4.28 | 4.280000000000001 ± 0.006 | Superada |
| Departamental | Mapa 2022 · Nariño · TGP = Tabla 4 | 74.84 | 74.84 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · TO = Tabla 4 | 70.2414 | 70.24 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · LU1 = Tabla 4 | 6.1446 | 6.14 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · LU2 = Tabla 4 | 19.6332 | 19.63 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · LU3 = Tabla 4 | 12.847 | 12.85 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · LU4 = Tabla 4 | 25.3724 | 25.37 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · Latencia = Tabla 4 | 77.5118 | 77.51 ± 0.005 | Superada |
| Departamental | Mapa 2022 · Nariño · LU4 = Tabla 4 | 25.3724 | 25.37 ± 0.005 | Superada |
| Simulador | Sin cierre el efecto es cero · A | -0.0 | 0 | Superada |
| Simulador | Cierre total = − componente explicado · A | -1.6854 | -1.6854 ± 0.02 | Superada |
| Simulador | Fracciones fuera de rango se acotan a 100 % · A | -1.6854 | -1.6854 ± 1e-09 | Superada |
| Simulador | Fracciones negativas se acotan a 0 · A | -0.0 | 0 | Superada |
| Simulador | Respuesta monótona en la fracción de cierre · A · ESCOLARIDAD |  |  | Superada |
| Simulador | |efecto| ≤ suma de |contribuciones| · A |  |  | Superada |
| Simulador | Sin cierre el efecto es cero · B | -0.0 | 0 | Superada |
| Simulador | Cierre total = − componente explicado · B | -2.2604 | -2.2604 ± 0.02 | Superada |
| Simulador | Fracciones fuera de rango se acotan a 100 % · B | -2.2604 | -2.2604 ± 1e-09 | Superada |
| Simulador | Fracciones negativas se acotan a 0 · B | -0.0 | 0 | Superada |
| Simulador | Respuesta monótona en la fracción de cierre · B · INFORMAL |  |  | Superada |
| Simulador | |efecto| ≤ suma de |contribuciones| · B |  |  | Superada |
| Simulador | Canal de inversión acotado a [0, 1] |  |  | Superada |
| Simulador | Canal de inversión: 10 % × 0,5 = 5 % de cierre | 0.05 | 0.05 ± 1e-12 | Superada |
| Simulador | Impulso-respuesta permanente parte de 0 | -0.0 | 0.0 ± 1e-12 | Superada |
| Simulador | A la vida media se alcanza el 50 % del efecto | 50.0 | 50.0 ± 1e-09 | Superada |
| Simulador | La respuesta permanente nunca sobrepasa el efecto de largo plazo |  |  | Superada |
| Simulador | La respuesta transitoria decae monótonamente |  |  | Superada |
| Simulador | Parámetros extremos se acotan (sin explosión) | 21 | ≤ 21 periodos | Superada |
| Asistente | Corpus del modelo RAG con artículo, referencias, fichas y conocimiento de la app | 439 | cinco fuentes | Superada |
| Asistente | Fichas de datos generadas desde los CSV | 129 | ≥ 80 | Superada |
| Asistente | Ficha Tabla 4 · Nariño 2023 copia LU4 de la tabla | 24,70 % | 24,70 % | Superada |
| Asistente | Responde «¿Qué es la LUA 1?» | LU1 (a veces escrito LUA 1) es la tasa de desocupación: desocupados sobre fuerza de trabaj… | contiene «tasa de desocupación» | Superada |
| Asistente | Responde «¿Cuánto es la latencia en la zona rural de Nariño?» | Centros poblados y rural disperso · Nariño — latencia: 86,6 %. [1] Ficha completa: Indicad… | contiene «86,6» | Superada |
| Asistente | Responde «¿Por qué la brecha cambia de signo entre LU1 y LU4?» | En 2025, LU4 fue de 23,4 % en el departamento y 19,2 % en el país, mientras LU1 fue de 6,0… | contiene «cambia de signo» | Superada |
| Asistente | Responde «¿Qué explica la descomposición de Oaxaca-Blinder?» | La descomposición de Oaxaca-Blinder matiza esa lectura. [2] Se adopta como referencia el m… | contiene «38,3» | Superada |
| Asistente | Responde «¿Cómo funciona el simulador?» | El simulador no reestima modelos. Parte de las contribuciones explicadas por variable de l… | contiene «no reestima» | Superada |
| Asistente | Responde «¿Quiénes integran el equipo y qué rol tiene cada uno?» | Equipo y roles: el equipo investigador lo integran Geovanny Andrés Betancourt Andrade, aná… | contiene «Betancourt» | Superada |
| Asistente | Responde «¿Cuánto fue LU4 en Nariño en 2023?» | Nariño 2023 — LU4, subutilización compuesta: 24,70 %. [1] Ficha completa: Nariño, 2023 (Ta… | contiene «24,70» | Superada |
| Asistente | Responde «What was LU4 in Nariño in 2025?» | Nariño 2025 — LU4, composite underutilization: 23.43 %. [1] Full record: Nariño, 2025 (Tab… | contiene «23.43» | Superada |
| Asistente | Responde «¿Cuál es el LU4 de Antioquia?» | Antioquia 2022 — LU4, subutilización compuesta: 19,2 %. [1] Ficha completa: Antioquia, 202… | contiene «19,2» | Superada |
| Asistente | Pregunta de seguimiento «¿Y en Colombia?» tras LU4 de Nariño 2025 | Colombia 2025 — LU4, subutilización compuesta: 19,15 %. [1] Ficha completa: Colombia, 2025… | contiene «19,15» | Superada |
| Asistente | Rechaza pregunta fuera del artículo: «¿Cuál es la capital de Francia?» | rechazada | rechazada | Superada |
| Asistente | Rechaza pregunta fuera del artículo: «¿Quién ganó el mundial de fútbol?» | rechazada | rechazada | Superada |
| Asistente | Rechaza pregunta fuera del artículo: «What is the population of Japan?» | rechazada | rechazada | Superada |
| Asistente | Exactitud en el conjunto de ajuste (40 preguntas) | 40/40 | ≥ 90% | Superada |
| Asistente | Exactitud en el conjunto de control (17 preguntas) | 17/17 | ≥ 85% | Superada |
| Asistente | Exactitud en el conjunto de dudas abiertas (22 preguntas) | 22/22 | ≥ 85% | Superada |
| Asistente | Exactitud en el conjunto de preguntas nuevas (15 preguntas) | 15/15 | ≥ 80% | Superada |
| Asistente | Comparación entre territorios con el valor de cada ficha | Comparación: Nariño 2024: LU4 27,02 % [1] · Colombia 2024: LU4 20,69 % [2].… | 27,02 y 20,69 | Superada |
| Asistente | Título «Asistente investigativo (modelo RAG)» en la página y en la navegación |  |  | Superada |
| Asistente | Sin clave de API funciona en modo extractivo |  |  | Superada |
| Mapa | Geometría en formato «códigos DANE (gist, MGN)»: 33 departamentos identificados | 33 | 33 | Superada |
| Mapa | Geometría en formato «códigos ISO 3166-2 (geoBoundaries)»: 33 departamentos identificados | 33 | 33 | Superada |
| Mapa | Geometría en formato «Natural Earth (con otro país)»: 33 departamentos identificados | 33 | 33 | Superada |
| Mapa | Geometría en formato «solo nombres (con alias)»: 33 departamentos identificados | 33 | 33 | Superada |
| Mapa | San Andrés se reubica dentro del recuadro insular |  | dentro del recuadro | Superada |
| Mapa | Enclave (Bogotá) se dibuja después de Cundinamarca y sin huecos | posiciones 0 → 32 | Bogotá encima | Superada |
| Mapa | Interpolación de color: extremos de la escala |  |  | Superada |
| Mapa | Interpolación de color: punto medio de la escala divergente es neutro |  |  | Superada |
| Mapa | Modo «Nivel del indicador»: valor para los 33 departamentos | 33 | 33 | Superada |
| Mapa | Modo «Nivel del indicador»: 33 polígonos + contorno de Nariño + barra de color | 35 | 35 | Superada |
| Mapa | Modo «Nivel del indicador»: sin Mapbox, teselas ni proyecciones externas |  |  | Superada |
| Mapa | Modo «Diferencia frente a Nariño»: valor para los 33 departamentos | 33 | 33 | Superada |
| Mapa | Modo diferencia: Nariño = 0 | 0.0 | 0.0 ± 1e-12 | Superada |
| Mapa | Modo «Diferencia frente a Nariño»: 33 polígonos + contorno de Nariño + barra de color | 35 | 35 | Superada |
| Mapa | Modo «Diferencia frente a Nariño»: sin Mapbox, teselas ni proyecciones externas |  |  | Superada |
| Mapa | Modo «Diferencia frente al total nacional»: valor para los 33 departamentos | 33 | 33 | Superada |
| Mapa | Modo «Diferencia frente al total nacional»: 33 polígonos + contorno de Nariño + barra de color | 35 | 35 | Superada |
| Mapa | Modo «Diferencia frente al total nacional»: sin Mapbox, teselas ni proyecciones externas |  |  | Superada |
| Mapa | Puesto de Nariño en LU1 coherente con el orden | 24 de 24 |  | Superada |
| Mapa | Nariño sube de puesto entre LU1 y LU4 (2022) | LU1 24 → LU4 9 | puesto LU4 < puesto LU1 | Superada |
| Mapa | Posiciones relativas en [0, 1] para los 33 departamentos |  |  | Superada |
| Mapa | Geometría real de Colombia presente en data/geo/ | falta: ejecutar scripts/descargar_geo.py | archivo local | Pendiente |
| Diseño | Contraste WCAG · Texto sobre fondo | 13.83:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Texto sobre tarjeta | 15.34:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Texto secundario sobre tarjeta | 5.88:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Acento terracota sobre tarjeta | 5.36:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Texto claro sobre barra lateral | 12.66:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Texto blanco sobre portada | 12.36:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Texto del asistente sobre fondo blanco | 18.88:1 | ≥ 4,5:1 | Superada |
| Diseño | Contraste WCAG · Marcador de la caja de chat | 4.83:1 | ≥ 4,5:1 | Superada |
| Páginas | La página «portada» se ejecuta sin errores | 0 gráficos | sin errores | Superada |
| Páginas | La página «equipo» se ejecuta sin errores | 0 gráficos | sin errores | Superada |
| Páginas | La página «resultados-medicion» se ejecuta sin errores | 8 gráficos | sin errores | Superada |
| Páginas | La página «resultados-estructura» se ejecuta sin errores | 4 gráficos | sin errores | Superada |
| Páginas | La página «mapa» se ejecuta sin errores | 2 gráficos | sin errores | Superada |
| Páginas | La página «simulador» se ejecuta sin errores | 2 gráficos | sin errores | Superada |
| Páginas | La página «asistente» se ejecuta sin errores | 0 gráficos | sin errores | Superada |
| Páginas | La página «metodologia» se ejecuta sin errores | 0 gráficos | sin errores | Superada |
| Código | Compila sin errores · app.py |  |  | Superada |
| Código | Sin importaciones sin uso · app.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · app.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/__init__.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/__init__.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/__init__.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/asistente.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/asistente.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/asistente.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/contenido.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/contenido.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/contenido.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/contexto.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/contexto.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/contexto.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/datos.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/datos.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/datos.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/estilos.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/estilos.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/estilos.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/geodatos.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/geodatos.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/geodatos.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/graficos.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/graficos.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/graficos.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/hallazgos.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/hallazgos.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/hallazgos.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/mapas.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/mapas.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/mapas.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/simulador.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/simulador.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/simulador.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · src/territorio.py |  |  | Superada |
| Código | Sin importaciones sin uso · src/territorio.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · src/territorio.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/__init__.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/__init__.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/__init__.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/asistente_pagina.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/asistente_pagina.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/asistente_pagina.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/equipo.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/equipo.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/equipo.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/mapa.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/mapa.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/mapa.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/metodologia.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/metodologia.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/metodologia.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/portada.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/portada.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/portada.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/resultados_estructura.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/resultados_estructura.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/resultados_estructura.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/resultados_medicion.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/resultados_medicion.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/resultados_medicion.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · paginas/simulador_pagina.py |  |  | Superada |
| Código | Sin importaciones sin uso · paginas/simulador_pagina.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · paginas/simulador_pagina.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · scripts/auditoria.py |  |  | Superada |
| Código | Sin importaciones sin uso · scripts/auditoria.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · scripts/auditoria.py | ninguno | ninguno | Superada |
| Código | Compila sin errores · scripts/descargar_geo.py |  |  | Superada |
| Código | Sin importaciones sin uso · scripts/descargar_geo.py | ninguna | ninguna | Superada |
| Código | Sin marcadores pendientes ni depuración · scripts/descargar_geo.py | ninguno | ninguno | Superada |
| Código | La página define render() · asistente_pagina.py |  |  | Superada |
| Código | La página define render() · equipo.py |  |  | Superada |
| Código | La página define render() · mapa.py |  |  | Superada |
| Código | La página define render() · metodologia.py |  |  | Superada |
| Código | La página define render() · portada.py |  |  | Superada |
| Código | La página define render() · resultados_estructura.py |  |  | Superada |
| Código | La página define render() · resultados_medicion.py |  |  | Superada |
| Código | La página define render() · simulador_pagina.py |  |  | Superada |
