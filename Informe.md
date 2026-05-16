# Taller DICOM - Informática Médica

## Integrantes
- Sarita Castañeda Lopez


---

## 1. Descripción del proyecto

Este proyecto es una aplicación en Python que automatiza el procesamiento de archivos DICOM, que es el formato estándar para guardar imágenes médicas como radiografías, tomografías y resonancias magnéticas.

El programa hace lo siguiente:
- Lee todos los archivos DICOM de una carpeta
- Extrae la información de cada archivo (nombre del paciente, fecha, tipo de imagen, etc.)
- Organiza esa información en una tabla con Pandas y la guarda en un CSV
- Calcula el promedio de intensidad de los píxeles de cada imagen usando NumPy
- Procesa las imágenes con OpenCV: mejora el contraste y detecta los bordes
- Guarda las imágenes procesadas como archivos PNG

La idea es simular lo que hace un software real de gestión de imágenes médicas como dcm4chee, pero de forma simplificada.

---

## 2. DICOM y HL7: interoperabilidad en salud

En los hospitales hay muchos sistemas distintos: el del laboratorio, el de radiología, el de historias clínicas, etc. Para que todos esos sistemas puedan comunicarse entre sí sin problemas, existen estándares como DICOM y HL7.

**DICOM** (Digital Imaging and Communications in Medicine) es el estándar que se usa específicamente para las imágenes médicas. Un archivo DICOM no solo contiene la imagen sino también toda la información del paciente y del estudio dentro del mismo archivo. Gracias a esto, cualquier software de radiología en cualquier hospital del mundo puede abrir y entender ese archivo sin importar quién lo creó.

**HL7** (Health Level 7) es un estándar diferente. No maneja imágenes sino el intercambio de información clínica en texto, como resultados de laboratorio, órdenes médicas, diagnósticos o historias clínicas. Es el lenguaje que usan los sistemas hospitalarios para enviarse mensajes entre sí, por ejemplo cuando el médico ordena un examen y esa orden llega automáticamente al laboratorio.

La diferencia principal es que DICOM se enfoca en imágenes y HL7 en datos clínicos en general. Los dos son complementarios: HL7 puede enviar la orden de un estudio y DICOM se encarga de guardar y transmitir la imagen resultante. Juntos permiten que un hospital funcione de forma integrada y que la información del paciente fluya correctamente entre los diferentes servicios.

---

## 3. Ecualización de histograma y detección de bordes con Canny en imágenes médicas

### Ecualización de histograma

La ecualización de histograma es una técnica que redistribuye los valores de brillo de una imagen para mejorar el contraste. En imágenes médicas esto puede ser muy útil porque muchas veces las diferencias entre tejidos son muy sutiles y difíciles de ver a simple vista.

**Ventajas:**
- Hace visibles estructuras que antes estaban muy oscuras o muy claras
- Es fácil de aplicar y no requiere conocer nada sobre el contenido de la imagen
- Puede ayudar a que un médico o un algoritmo detecte mejor ciertas áreas de interés

**Limitaciones:**
- Al redistribuir los valores de brillo puede distorsionar la imagen y hacer que algunas zonas parezcan más brillantes o más oscuras de lo que realmente son
- En imágenes médicas esto es problemático porque los valores de intensidad tienen un significado clínico real. Por ejemplo en una tomografía, los valores de los píxeles indican densidades de tejido y alterarlos puede llevar a interpretaciones incorrectas
- No distingue entre ruido y señal real, así que también amplifica el ruido

**Cuándo usarla:**
Es útil como paso de preprocesamiento para algoritmos de detección automática, o para visualización cuando solo se quiere ver si hay algo ahí. No es recomendable usarla cuando se necesita mantener los valores originales de intensidad para diagnóstico o medición.

### Detección de bordes con Canny

El algoritmo de Canny detecta los bordes en una imagen buscando cambios bruscos de intensidad entre píxeles vecinos. En imágenes médicas esos bordes suelen coincidir con los límites entre órganos, huesos o tejidos.

**Ventajas:**
- Resalta las estructuras anatómicas y sus contornos
- Es útil para segmentar órganos o detectar automáticamente estructuras de interés
- Reduce la imagen a sus contornos esenciales, lo que puede facilitar el análisis posterior

**Limitaciones:**
- Es muy sensible al ruido, lo que puede generar bordes falsos que no corresponden a ninguna estructura real
- Los umbrales hay que ajustarlos según el tipo de imagen. Lo que funciona bien para una radiografía puede no funcionar para una resonancia
- En imágenes con mucho detalle como tomografías, puede detectar demasiados bordes y dificultar la interpretación

**Cuándo usarla:**
Es útil en preprocesamiento para modelos de inteligencia artificial que necesitan segmentar órganos, o para medir el tamaño de estructuras. Sería perjudicial usarla directamente para diagnóstico porque elimina mucha información de la imagen original.

---

## 4. Dificultades encontradas e importancia de Python

### Dificultades

Una de las primeras dificultades fue entender la estructura de los archivos DICOM. No todos los archivos tienen los mismos campos, algunos están anonimizados y les faltan datos como el nombre del paciente o la fecha del estudio, así que hubo que manejar esos casos para que el programa no fallara.

Otra dificultad fue el procesamiento de las imágenes con OpenCV. Las imágenes DICOM pueden tener 12 o 16 bits de profundidad y OpenCV solo trabaja con imágenes de 8 bits, así que fue necesario normalizar los valores antes de procesarlas. Además, no todos los archivos DICOM contienen imágenes (algunos son reportes o planes de tratamiento), lo que generaba errores que había que capturar correctamente.

También hubo archivos con formatos de compresión que pydicom no podía decodificar directamente, lo que hacía que el pixel_array no estuviera disponible aunque el archivo sí fuera un DICOM válido.

### Importancia de Python para el análisis de datos médicos

Python se ha convertido en una herramienta muy importante en el área médica porque reúne en un solo lenguaje todo lo que se necesita para trabajar con datos de salud. Con pydicom se pueden leer archivos del estándar médico más usado en el mundo, con NumPy se hacen cálculos sobre los datos de las imágenes, con Pandas se organiza la información de forma estructurada y con OpenCV se procesan las imágenes de manera eficiente.

Además Python es de código abierto, lo que significa que cualquier hospital o investigador puede usarlo sin pagar licencias costosas. Esto es especialmente importante en países donde los recursos son limitados pero la necesidad de procesar datos médicos es igual de grande.

---

## Cómo correr el programa

**1. Activar el entorno virtual**
```bash
venv\Scripts\activate
```

**2. Instalar librerías** (solo la primera vez)
```bash
pip install pydicom numpy pandas opencv-python
```

**3. Ejecutar**
```bash
python procesador_dicom.py
```

---

## Archivos de salida

- `metadatos.csv` — tabla con los metadatos de todos los archivos DICOM
- `imagenes_procesadas/` — carpeta con las imágenes procesadas en PNG

---

## Librerías usadas

- `pydicom` — leer archivos DICOM
- `numpy` — calcular promedio de píxeles
- `pandas` — organizar datos en tabla
- `opencv-python` — procesar imágenes
