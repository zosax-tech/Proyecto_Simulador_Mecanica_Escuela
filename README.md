[README_Simulador_Cargas.md](https://github.com/user-attachments/files/35962179/README_Simulador_Cargas.md)
# Simulador de cargas eléctricas, fuerzas y campo eléctrico

## Integrantes
- Nombre(s): Roldan Serrano Omner Laman
- Grupo: 2CV2

## Descripción
Programa en Python para representar cargas eléctricas puntuales en una o dos dimensiones. Calcula las fuerzas individuales y la fuerza neta sobre una carga seleccionada, además del campo eléctrico total en varios puntos. Muestra los resultados numéricos y una representación gráfica de las cargas, las fuerzas y el campo eléctrico.

## Fundamento físico
El simulador aplica la ley de Coulomb:

`F = k |q1 q2| / r²`

y el campo eléctrico de una carga puntual:

`E = k |q| / r²`

La dirección se determina usando el signo de las cargas. Para varias cargas se aplica el principio de superposición, sumando vectorialmente las fuerzas o los campos. La relación entre campo y fuerza es `F⃗ = q E⃗`.

Se utiliza `k = 8.99 × 10⁹ N·m²/C²`.

## Lenguaje y librerías
- **Python 3:** lenguaje del programa.
- **Tkinter:** interfaz gráfica.
- **NumPy:** operaciones numéricas y cálculo de campos en la malla.
- **Matplotlib:** gráficas, vectores y líneas de campo.

Tkinter normalmente viene incluido con Python. En algunas distribuciones de Linux puede ser necesario instalar el paquete `python3-tk`.

## Archivos del proyecto
- `simulador_cargas.py`: código fuente principal.
- `README.md`: instrucciones del proyecto.
- `requirements.txt`: dependencias externas, si se entrega junto con el código.

## Instalación
1. Instalar Python 3 (lo puedes descargar en lapagina oficial: https://www.python.org/downloads/ ).
2. Guardar `simulador_cargas.py` en una carpeta.
3. Abrir una terminal dentro de esa carpeta.
4. Instalar las librerías externas:

```bash
python -m pip install numpy matplotlib
```

Si no descargar con el archivo enviado `requirements.txt` con la siguiente linea en la terminal.

```bash
pip install -r requirements.txt
```

En algunos equipos el comando para ejecutar Python puede ser `python3` en lugar de `python` o tambien `py`.

## Ejecución
Ejecutar desde la terminal:

```bash
python simulador_cargas.py
```
o si no te deja usa:
```bash
py simulador_cargas.py
```

Se abrirá la ventana del simulador.

Nota:Para poder compilarlo tienes que tener la ultima version de python

## Cómo utilizar el programa
1. Elegir el modo **1D (eje x)** o **2D (plano x-y)**.
2. Seleccionar las unidades de carga y distancia.
3. Escribir el valor de cada carga con su signo y su posición. En 2D también se debe indicar la coordenada y.
4. Presionar **Agregar** para registrar cada carga.
5. Seleccionar la carga sobre la que se calculará la fuerza.
6. Introducir los puntos donde se desea calcular el campo eléctrico. El proyecto solicita al menos tres puntos.
7. En 2D se pueden activar las líneas de campo.
8. Presionar **CALCULAR Y DIBUJAR** para obtener los resultados y la gráfica.

## Ejemplos incluidos
El programa incluye tres botones para cargar los casos de prueba:

- **Caso 1 (1D):** tres cargas sobre el eje x. Calcula la fuerza neta sobre la carga central y el campo en tres puntos.
- **Caso 2 (2D):** tres cargas en el plano. Calcula las fuerzas y la fuerza neta sobre una carga seleccionada, además del campo en tres puntos.
- **Caso 3 (campo):** dos cargas de signos opuestos. Calcula el campo eléctrico total en tres puntos.

## Unidades
El programa acepta:
- Carga: C, mC, µC y nC.
- Posición: m, cm y mm.

Los datos se convierten internamente a coulombs y metros antes de aplicar las ecuaciones.

## Validaciones y consideraciones
- No se aceptan cargas con valor cero.
- No se permiten dos cargas en la misma posición.
- No se calcula el campo exactamente en la posición de una carga.
- Una carga no se incluye en el cálculo de la fuerza sobre sí misma.
- El modelo considera cargas puntuales y condiciones electrostáticas ideales.
- El proyecto solicita al menos tres cargas en el modo 2D. En la versión revisada, la validación del botón de cálculo permite continuar con dos cargas; se recomienda cambiarla para que exija tres cuando el modo sea 2D.

## Referencia
Proyecto final – Tercer parcial, Mecánica y Electromagnetismo. Presentación de clase: *Campo eléctrico y fuerzas eléctricas*, Dr. David Correa Coyac, Unidad 2.1.
