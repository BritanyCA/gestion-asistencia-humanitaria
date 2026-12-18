"""Controles compartidos para buscar registros y volver al menú principal.
Grupo 10: Britany Mercedes Campos Aguilar
"""

import tkinter as tk
from tkinter import ttk


def agregar_busqueda(padre, tabla):
    """Agrega una búsqueda que resalta coincidencias sin ocultar registros.

    La lista completa permanece visible. La búsqueda revisa los valores de todas
    las columnas de cada fila, prioriza coincidencias exactas y selecciona la
    fila encontrada. Si hay varias coincidencias, cada búsqueda avanza a la
    siguiente; al llegar al final, continúa desde el inicio.
    """
    barra = ttk.Frame(padre)
    barra.pack(fill="x", pady=(0, 8))

    ttk.Label(barra, text="Buscar:").pack(side="left", padx=(2, 5))
    criterio = tk.StringVar()
    entrada = ttk.Entry(barra, textvariable=criterio, width=32)
    entrada.pack(side="left", padx=4)
    resultado = ttk.Label(barra, text="")
    resultado.pack(side="left", padx=8)

    # Conserva el término anterior para reiniciar el recorrido si cambia.
    ultimo_criterio = {"texto": ""}
    siguiente_indice = {"valor": 0}

    def buscar(_evento=None):
        """Resalta la siguiente fila que coincide y deja la lista intacta."""
        texto = criterio.get().strip().casefold()

        if not texto:
            resultado.config(text="Escriba un dato para buscar.")
            entrada.focus_set()
            return

        filas = tabla.get_children("")
        if not filas:
            resultado.config(text="La lista no tiene registros.")
            return

        # Un nuevo término inicia la búsqueda desde la primera fila.
        if texto != ultimo_criterio["texto"]:
            ultimo_criterio["texto"] = texto
            siguiente_indice["valor"] = 0

        coincidencias_exactas = []
        coincidencias_parciales = []

        # Solo se inspeccionan los valores; ninguna fila se elimina ni se filtra.
        for indice, identificador in enumerate(filas):
            valores = [
                str(valor).strip().casefold()
                for valor in tabla.item(identificador, "values")
            ]
            if any(valor == texto for valor in valores):
                coincidencias_exactas.append((indice, identificador))
            elif any(texto in valor for valor in valores):
                coincidencias_parciales.append((indice, identificador))

        coincidencias = coincidencias_exactas or coincidencias_parciales
        if not coincidencias:
            resultado.config(text="No se encontraron coincidencias.")
            return

        posicion = siguiente_indice["valor"] % len(coincidencias)
        indice, identificador = coincidencias[posicion]

        # Selecciona y desplaza la vista hasta el registro sin cambiar la lista.
        tabla.selection_set(identificador)
        tabla.focus(identificador)
        tabla.see(identificador)
        tabla.focus_set()
        tabla.update_idletasks()

        resultado.config(
            text=f"Registro {indice + 1} de {len(filas)} "
                 f"(coincidencia {posicion + 1} de {len(coincidencias)})."
        )
        siguiente_indice["valor"] = posicion + 1

    ttk.Button(barra, text="Buscar", command=buscar).pack(side="left", padx=4)
    entrada.bind("<Return>", buscar)
    return barra


def agregar_boton_atras(padre, ventana):
    """Agrega un botón para cerrar el módulo y regresar al menú principal."""
    barra = ttk.Frame(padre)
    barra.pack(fill="x", pady=(0, 8))

    ttk.Button(
        barra,
        text="← Atrás",
        command=ventana.destroy
    ).pack(side="right", padx=4)

    return barra
