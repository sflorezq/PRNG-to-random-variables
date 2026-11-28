from openpyxl import Workbook
import pandas as pd


class GestorArchivos:
    @staticmethod
    def cargar_excel(ruta: str, columna: str | None = None) -> list[float]:
        df = pd.read_excel(ruta)
        col = columna if columna and columna in df.columns else df.columns[0]
        numeros = df[col].dropna().tolist()
        return [min(max(float(x), 1e-12), 1.0 - 1e-12) for x in numeros]

    @staticmethod
    def exportar_excel(numeros: list[float], ruta: str, metadatos: dict | None = None) -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = "Números Aleatorios"

        ws.append(["Números Aleatorios U(0,1)"])
        ws.append([f"Total: {len(numeros)}"])
        if metadatos:
            detalle = ", ".join(f"{k}={v}" for k, v in metadatos.items())
            ws.append([f"Parámetros: {detalle}"])
        ws.append([])

        for numero in numeros:
            ws.append([numero])

        wb.save(ruta)

    @staticmethod
    def exportar_reporte_txt(contenido: str, ruta: str) -> None:
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(contenido)