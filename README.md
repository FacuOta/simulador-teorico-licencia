# Simulador Teórico de Licencia de Conducir

Este proyecto es un fork de [teorico-licencia-conducir](https://github.com/ivo-pfaffen/teorico-licencia-conducir).

Surgió de mi necesidad de prepararme para el examen teórico de conducción y de las ganas de contar con una interfaz gráfica que hiciera el proceso de estudio más cómodo y accesible.

Aún se mantiene la versión de consola original, por si uno prefiere utilizarla.

## Requisitos

```bash
pip install PySide6
```

## Con interfaz

```bash
python programa.py
```

## Versión de consola

```bash
python test.py
```

## Cómo funciona

Las preguntas salen de `preguntas.csv`, con una fila por pregunta: el enunciado,
hasta cuatro opciones y cuál es la correcta. Las que llevan gráfico tienen su
imagen en `imagenes/`, nombrada con el número de la pregunta.

Para agregar o corregir preguntas alcanza con editar el CSV; no hay que tocar
código.

El examen toma preguntas al azar, muestra si acertaste después de cada
respuesta, y al terminar da el porcentaje. Se aprueba con el 70%.
