# OrgPDF

OrgPDF es una aplicación de Windows que organiza certificados PDF en carpetas por estudiante. Lee el nombre de cada estudiante del nombre del archivo y crea las carpetas dentro de la ruta que elijas.

## Requisitos

- Windows.
- Python 3.12 o posterior con Tkinter. El instalador oficial de Python para Windows incluye la opción «tcl/tk and IDLE».

## Tutorial

1. En GitHub, pulsa **Code → Download ZIP** y extrae el archivo ZIP.
2. Abre la carpeta extraída y haz doble clic en **OrgPDF.pyw**. Si Windows no abre el archivo, abre PowerShell en esa carpeta y ejecuta `py .\OrgPDF.pyw`.
3. Pega la ruta de la carpeta que contiene los certificados o selecciónala con **Examinar**.
4. Pulsa **Organizar certificados**.
5. Consulta en la misma ventana los PDF movidos y los avisos. Abre la carpeta de origen para ver las nuevas carpetas por estudiante.

## Nombres de archivo

El formato es `CERT-<número>-<nombre_del_estudiante>.pdf`. Por ejemplo, `CERT-12345-ANA_PEREZ.pdf` se mueve a la carpeta `ANA PEREZ` y conserva su nombre original.

OrgPDF procesa los PDF ubicados directamente en la carpeta seleccionada. Avisa cuando el total por estudiante es distinto de seis. Los archivos con formato desconocido y los duplicados permanecen en la carpeta de origen.

## Vista de la aplicación

![Ventana de OrgPDF después de organizar 12 certificados de ejemplo](orgpdf.png)

## Demostración en video

La demostración recorre la selección de la carpeta y muestra el resultado con dos estudiantes ficticios.

![Demostración animada de cómo usar OrgPDF](tutorial.gif)

[Descargar el video (AVI, 18 segundos)](tutorial.avi?raw=true)

