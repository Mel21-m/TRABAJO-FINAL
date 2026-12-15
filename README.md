# El Fenómeno del Niño y el turismo en el Perú 
Este es un prototipo de pipeline de datos que integra información climática y turística para analizar la relación entre el Fenómeno del Niño 2026 y la variación del turismo en Piura, La Libertad, Ica, Cusco, Tumbes, Ancash y Loreto.

## Integrantes 

| Usuario | Alumno | Regiones |
|---|---|---|
| @camote11 | Sánchez Cáceres Danuska Brunela | Cusco y Tumbes |
| @Mel21-m | Meneses Miguel Melany Margot | Piura y Ancash |
| @Frdiazb | Diaz Barbosa Francisco Roberto | La Libertad y Loreto |
| @alexb2k | Bustamante Bustamante Alex Kelvin | Ica |

## Fuentes de datos

| Dato | Fuente | Archivo |
| --- | --- | --- |
| Índice Costero El Niño | IMARPE | ICEN.txt |
| Clima (temperatura y precipitación) | SENAMHI | carpetas data_<'region'>/ |
| Arribos a hospedajes | MINCETUR | datos-completos-turismo-ocupabilidad.cvs |

## Limitaciones
- El análisis usa pocos meses por región, por lo que las correlaciones son exploratorias y no demuestran causalidad.
- El turismo también depende de otros factores además del clima.
- El clima regional es el promedio de las estaciones disponibles.

## Cómo ejecutarlo
---python
pip install -r requirements.txt
Ejecutar el siguiente código en la terminal:
python -m streamlit run dashboard.py

## Dashboard
https://trabajo-final-aps3borrdjynehnuhgqnkj.streamlit.app/
