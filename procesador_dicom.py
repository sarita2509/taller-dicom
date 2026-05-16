# Taller - Informática Médica
# Integrante 1: Sarita Castañeda López


# importamos todas las librerias que necesitamos
import os
import pydicom
import numpy as np
import pandas as pd
import cv2


# Creamos la clase principal que va a manejar todo el proceso
class ProcesadorDICOM:

    # el constructor recibe la carpeta donde estan los dicom y donde guardar las imagenes
    def __init__(self, carpeta_entrada, carpeta_salida):
        self.carpeta_entrada = carpeta_entrada
        self.carpeta_salida = carpeta_salida
        self.lista_datasets = []   # aqui guardamos los archivos dicom cargados
        self.datos = []            # aqui guardamos los metadatos de cada archivo

        # si la carpeta de salida no existe la creamos
        if not os.path.exists(self.carpeta_salida):
            os.makedirs(self.carpeta_salida)

    
    # metodo para cargar los archivos dicom del directorio
   
    def cargar_archivos(self):
        print("Buscando archivos DICOM en:", self.carpeta_entrada)

        # recorremos todos los archivos del directorio
        for nombre_archivo in os.listdir(self.carpeta_entrada):
            ruta_completa = os.path.join(self.carpeta_entrada, nombre_archivo)

            # intentamos leer el archivo como DICOM
            try:
                dataset = pydicom.dcmread(ruta_completa)
                # guardamos la ruta dentro del dataset para usarla despues
                dataset.ruta = ruta_completa
                self.lista_datasets.append(dataset)
                print("  Cargado:", nombre_archivo)

            except Exception as e:
                # si el archivo no es DICOM valido lo saltamos
                print("  Saltando archivo no valido:", nombre_archivo)

        print("Total de archivos cargados:", len(self.lista_datasets))

   
    # metodo para sacar los metadatos de cada archivo
   
    def extraer_metadatos(self):
        print("\nExtrayendo metadatos...")

        for dataset in self.lista_datasets:

            # usamos getattr para que si el tag no existe no de error
            # esto puede pasar porque algunos archivos estan anonimizados
            id_paciente       = getattr(dataset, "PatientID", None)
            nombre_paciente   = getattr(dataset, "PatientName", None)
            uid_estudio       = getattr(dataset, "StudyInstanceUID", None)
            descripcion       = getattr(dataset, "StudyDescription", None)
            fecha_estudio     = getattr(dataset, "StudyDate", None)
            modalidad         = getattr(dataset, "Modality", None)
            filas             = getattr(dataset, "Rows", None)
            columnas          = getattr(dataset, "Columns", None)

            # convertimos a string porque pydicom devuelve objetos especiales
            if nombre_paciente is not None:
                nombre_paciente = str(nombre_paciente)
            if uid_estudio is not None:
                uid_estudio = str(uid_estudio)

            # guardamos todo en un diccionario y lo agregamos a la lista
            fila = {
                "Archivo":           dataset.ruta,
                "PatientID":         id_paciente,
                "PatientName":       nombre_paciente,
                "StudyInstanceUID":  uid_estudio,
                "StudyDescription":  descripcion,
                "StudyDate":         fecha_estudio,
                "Modality":          modalidad,
                "Rows":              filas,
                "Columns":           columnas
            }

            self.datos.append(fila)

        # convertimos la lista de diccionarios a un dataframe de pandas
        self.dataframe = pd.DataFrame(self.datos)
        print("Metadatos extraidos de", len(self.datos), "archivos")

  
    # metodo para calcular la intensidad promedio de cada imagen
   
    def calcular_intensidad(self):
        print("\nCalculando intensidad promedio de pixeles...")

        intensidades = []

        for dataset in self.lista_datasets:
            try:
                # pixel_array nos da el arreglo de pixeles de la imagen
                pixeles = dataset.pixel_array
                promedio = np.mean(pixeles)
                intensidades.append(round(float(promedio), 2))

            except Exception:
                # algunos archivos dicom no tienen imagen (son reportes, etc)
                intensidades.append(None)

        # agregamos la columna al dataframe
        self.dataframe["IntensidadPromedio"] = intensidades
        print("Columna IntensidadPromedio agregada al dataframe")

  
    # metodo para procesar las imagenes con opencv

    def procesar_imagenes(self):
        print("\nProcesando imagenes con OpenCV...")

        for dataset in self.lista_datasets:
            try:
                pixeles = dataset.pixel_array

                # si la imagen tiene varios frames (3D) tomamos solo el primero
                if pixeles.ndim == 3:
                    pixeles = pixeles[0]

                # paso 1: normalizar a 8 bits (uint8)
                # los dicom pueden ser de 12 o 16 bits y opencv necesita 8 bits
                minimo = pixeles.min()
                maximo = pixeles.max()

                if maximo == minimo:
                    # si todos los pixeles tienen el mismo valor la imagen es negra
                    imagen_normalizada = np.zeros_like(pixeles, dtype=np.uint8)
                else:
                    imagen_normalizada = ((pixeles - minimo) / (maximo - minimo) * 255).astype(np.uint8)

                # paso 2: ecualizar el histograma para mejorar el contraste
                imagen_ecualizada = cv2.equalizeHist(imagen_normalizada)

                # paso 3: detectar bordes con el algoritmo de Canny
                # usamos umbral bajo=50 y alto=150 (relacion 1:3 que es la recomendada)
                # el umbral bajo detecta bordes suaves y el alto los bordes mas definidos
                imagen_bordes = cv2.Canny(imagen_ecualizada, 50, 150)

                # paso 4: guardar las imagenes procesadas
                # usamos el uid del estudio como nombre del archivo
                uid = getattr(dataset, "StudyInstanceUID", None)
                if uid is None:
                    # si no tiene uid usamos el nombre del archivo
                    uid = os.path.basename(dataset.ruta)

                # reemplazamos los puntos del uid para que sea un nombre valido
                nombre_base = str(uid).replace(".", "_")

                ruta_ecualizada = os.path.join(self.carpeta_salida, nombre_base + "_ecualizada.png")
                ruta_bordes     = os.path.join(self.carpeta_salida, nombre_base + "_bordes.png")

                cv2.imwrite(ruta_ecualizada, imagen_ecualizada)
                cv2.imwrite(ruta_bordes, imagen_bordes)

                print("  Imagenes guardadas para:", nombre_base)

            except Exception as e:
                # si el archivo no tiene pixeles (como los SR o PR) lo saltamos
                nombre = os.path.basename(dataset.ruta)
                print("  Sin imagen para procesar:", nombre)

    
    # metodo para guardar el dataframe como csv
   
    def guardar_csv(self, nombre_archivo="metadatos.csv"):
        self.dataframe.to_csv(nombre_archivo, index=False)
        print("\nDatos guardados en:", nombre_archivo)

   
    # metodo para mostrar el dataframe en consola

    def mostrar_datos(self):
        print("\n--- Tabla de metadatos ---")
        print(self.dataframe.to_string())



# codigo principal que ejecuta todo en orden

if __name__ == "__main__":

    # definimos las carpetas de entrada y salida
    CARPETA_DICOM  = "archivos_dicom"
    CARPETA_SALIDA = "imagenes_procesadas"

    # creamos el objeto procesador
    procesador = ProcesadorDICOM(CARPETA_DICOM, CARPETA_SALIDA)

    # ejecutamos los pasos en orden
    procesador.cargar_archivos()
    procesador.extraer_metadatos()
    procesador.calcular_intensidad()
    procesador.procesar_imagenes()

    # mostramos los datos y guardamos el csv
    procesador.mostrar_datos()
    procesador.guardar_csv()

    print("\nProceso terminado!")
