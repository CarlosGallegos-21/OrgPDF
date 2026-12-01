import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from unicodedata import normalize


def organizar(carpeta):
    grupos = {}
    mensajes = []
    total_movidos = total_avisos = 0
    for archivo in sorted(carpeta.iterdir()):
        if archivo.suffix.lower() != ".pdf" or not archivo.is_file():
            continue
        coincidencia = re.fullmatch(
            r"CERT-[0-9]+-([^\W\d_]+(?:[ _-]+[^\W\d_]+)*)",
            normalize("NFC", archivo.stem),
            re.IGNORECASE,
        )
        if coincidencia is None:
            mensajes.append(f"Formato desconocido: {archivo.name}")
            total_avisos += 1
            continue
        estudiante = re.sub(r"[ _]+", " ", coincidencia[1]).upper()
        grupos.setdefault(estudiante, []).append(archivo)

    if not grupos:
        mensajes.append("No hay certificados nuevos para organizar.")

    for estudiante, archivos in grupos.items():
        destino = carpeta / estudiante
        try:
            destino.mkdir(exist_ok=True)
            if destino.is_symlink() or destino.is_junction():
                mensajes.append(f"{estudiante}: la carpeta apunta a otra ubicación.")
                total_avisos += 1
                continue
        except OSError as error:
            mensajes.append(f"{estudiante}: {error}")
            total_avisos += 1
            continue

        movidos = 0
        for archivo in archivos:
            try:
                archivo.rename(destino / archivo.name)
            except FileExistsError:
                mensajes.append(f"Duplicado conservado en origen: {archivo.name}")
                total_avisos += 1
            except OSError as error:
                mensajes.append(f"No se pudo mover {archivo.name}: {error}")
                total_avisos += 1
            else:
                movidos += 1

        total = sum(p.is_file() and p.suffix.lower() == ".pdf" for p in destino.iterdir())
        total_movidos += movidos
        aviso = " (se esperaban 6)" if total != 6 else ""
        mensajes.append(f"{estudiante}: {movidos} movidos, {total} PDF{aviso}")
        total_avisos += bool(aviso)
    return mensajes, len(grupos), total_movidos, total_avisos



def crear_ventana():
    ventana = tk.Tk()
    ventana.title("OrgPDF")
    ventana.geometry("900x700")
    ventana.minsize(680, 620)
    fondo, panel, borde = "#0D1126", "#191F3D", "#30395D"
    blanco, suave, menta = "#F8F8FF", "#BFC9EA", "#61F5CF"
    ventana.configure(bg=fondo)
    ventana.columnconfigure(0, weight=1)
    ventana.rowconfigure(3, weight=1)

    estilo = ttk.Style(ventana)
    estilo.theme_use("clam")
    estilo.configure("Org.TButton", background="#30395D", foreground=blanco,
                     borderwidth=0, padding=(17, 11), font=("Segoe UI", 10, "bold"))
    estilo.map("Org.TButton", background=[("active", "#414D7D")])
    estilo.configure("Accion.TButton", background=menta, foreground="#10253C",
                     borderwidth=0, padding=(20, 12), font=("Segoe UI", 11, "bold"))
    estilo.map("Accion.TButton", background=[("active", "#A2FFE7")])

    hero = tk.Canvas(ventana, height=154, highlightthickness=0, bg="#382383")
    hero.grid(row=0, column=0, sticky="ew")

    def dibujar(portada):
        ancho = portada.width
        hero.delete("all")
        for x in range(0, ancho, 5):
            t = x / max(ancho, 1)
            color = "#%02x%02x%02x" % (int(55+41*t), int(34+35*t), int(142+72*t))
            hero.create_rectangle(x, 0, x+5, 154, fill=color, outline="")
        for radio in (60, 83, 106, 129):
            hero.create_oval(ancho-130-radio, 77-radio, ancho-130+radio, 77+radio,
                             outline="#987AF0", width=1)
        x = ancho - 130
        hero.create_rectangle(x-29, 38, x+31, 112, fill="#372575", outline="")
        hero.create_rectangle(x-40, 28, x+20, 102, fill="#F1EBFF", outline="")
        hero.create_rectangle(x-48, 53, x+27, 82, fill=menta, outline="")
        hero.create_text(x-10, 67, text="PDF", fill="#123850",
                         font=("Segoe UI", 12, "bold"))
        hero.create_text(28, 24, anchor="nw", text="OrgPDF", fill=blanco,
                         font=("Segoe UI", 37, "bold"))
        hero.create_text(32, 99, anchor="nw", text="Organiza tus certificados por estudiante",
                         fill="#EEE8FF", font=("Segoe UI", 13))

    hero.bind("<Configure>", dibujar)

    def tarjeta(fila, margen):
        marco = tk.Frame(ventana, bg=panel, highlightbackground=borde, highlightthickness=1)
        marco.grid(row=fila, column=0, sticky="nsew", padx=24, pady=margen)
        return marco

    def etiqueta(padre, texto, tamano, color=blanco, negrita=False):
        return tk.Label(padre, text=texto, bg=padre["bg"], fg=color,
                        font=("Segoe UI", tamano, "bold" if negrita else "normal"))

    carpeta_panel = tarjeta(1, (18, 12))
    carpeta_panel.columnconfigure(0, weight=1)
    etiqueta(carpeta_panel, "Carpeta de origen", 14, negrita=True).grid(
        row=0, column=0, sticky="w", padx=16, pady=(10, 0))
    etiqueta(carpeta_panel, "Las carpetas de estudiantes se crearán aquí mismo.", 10, suave).grid(
        row=1, column=0, sticky="w", padx=16, pady=(0, 9))
    ruta = tk.StringVar(master=ventana)
    entrada = tk.Entry(carpeta_panel, textvariable=ruta, bg=fondo, fg=blanco,
                       insertbackground=menta, relief="flat", font=("Segoe UI", 11),
                       highlightthickness=1, highlightbackground=borde, highlightcolor=menta)
    entrada.grid(row=2, column=0, sticky="ew", padx=(16, 8), ipady=8)
    entrada.focus_set()

    def examinar():
        seleccion = filedialog.askdirectory(parent=ventana, mustexist=True)
        if seleccion:
            ruta.set(seleccion)

    ttk.Button(carpeta_panel, text="Examinar…", command=examinar, style="Org.TButton").grid(
        row=2, column=1, padx=(0, 16))

    resumen = tk.Frame(ventana, bg=fondo)
    resumen.grid(row=2, column=0, sticky="ew", padx=24)
    cifras = []
    for i, (nombre, color) in enumerate(
        (("Estudiantes", "#BEABFF"), ("PDF movidos", menta), ("Avisos", "#FFD38A"))
    ):
        resumen.columnconfigure(i, weight=1, uniform="resumen")
        bloque = tk.Frame(resumen, bg=panel, highlightbackground=borde, highlightthickness=1)
        bloque.grid(row=0, column=i, sticky="ew", padx=(0, 8 if i < 2 else 0))
        tk.Frame(bloque, bg=color, width=4).pack(side="left", fill="y")
        etiqueta(bloque, nombre, 10, suave).pack(anchor="w", padx=11, pady=(6, 0))
        cifra = etiqueta(bloque, "—", 18, color, True)
        cifra.pack(anchor="w", padx=11, pady=(0, 5))
        cifras.append(cifra)

    detalle = tarjeta(3, (12, 18))
    detalle.columnconfigure(0, weight=1)
    detalle.rowconfigure(1, weight=1)
    etiqueta(detalle, "Resultado por estudiante", 14, negrita=True).grid(
        row=0, column=0, sticky="w", padx=16, pady=(9, 5))
    salida = tk.Text(detalle, wrap="word", height=4, bg=fondo, fg=blanco,
                     relief="flat", padx=12, pady=8, font=("Segoe UI", 10))
    salida.grid(row=1, column=0, sticky="nsew", padx=(16, 0), pady=(0, 14))
    barra = ttk.Scrollbar(detalle, orient="vertical", command=salida.yview)
    barra.grid(row=1, column=1, sticky="ns", padx=(0, 16), pady=(0, 14))
    salida.configure(yscrollcommand=barra.set)
    salida.tag_configure("bien", foreground=menta, spacing3=4)
    salida.tag_configure("aviso", foreground="#FFD38A", spacing3=4)
    salida.tag_configure("info", foreground=suave, spacing3=4)

    def mostrar(mensajes):
        salida.configure(state="normal")
        salida.delete("1.0", "end")
        for mensaje in mensajes:
            clase = "aviso" if "movidos," not in mensaje or "se esperaban" in mensaje else "bien"
            if mensaje.startswith(("Pega", "No hay")):
                clase = "info"
            salida.insert("end", mensaje + "\n", clase)
        salida.configure(state="disabled")

    def procesar():
        texto = ruta.get().strip().strip('"')
        valores = ("—", "—", "—")
        try:
            carpeta = Path(texto).expanduser() if texto else None
            if carpeta is None or not carpeta.is_dir():
                mensajes = ["Pega la ruta de una carpeta existente o selecciónala con Examinar."]
                entrada.focus_set()
            else:
                mensajes, *valores = organizar(carpeta)
        except (OSError, ValueError, RuntimeError) as error:
            mensajes = [f"No se pudo completar la organización: {error}"]
        for cifra, valor in zip(cifras, valores):
            cifra.configure(text=str(valor))
        mostrar(mensajes)

    ttk.Button(carpeta_panel, text="Organizar certificados", command=procesar,
               style="Accion.TButton").grid(row=3, column=0, sticky="w", padx=16, pady=11)
    ventana.bind("<Return>", lambda event: procesar())
    mostrar(["Pega una ruta o usa Examinar para empezar."])
    return ventana


if __name__ == "__main__":
    crear_ventana().mainloop()
