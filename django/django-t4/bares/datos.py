import json
from pathlib import Path
import unicodedata


RUTAS_DATOS = Path(__file__).parent / "bares.json"

with RUTAS_DATOS.open(encoding="utf-8") as fichero:
    BARES = json.load(fichero)



def listar_bares() -> list[dict]:
    """ Devuelve la lista completa de bares """
    return BARES


def obtener_bar(identificador: int) -> dict | None:
    """Devuelve el bar con ese identificador, o None si no existe."""
    
    for bar in BARES: 
        if bar["id"] == identificador:
            return bar
    return None


def listar_barrios() -> list[str]:
    barrios = set()  # un set no admite repetidos
    for bar in BARES:
        barrios.add(bar["barrio"])
    return sorted(barrios)  # sorted los ordena alfabéticamente


def normalizar_texto(texto):
    return unicodedata.normalize('NFC', texto.casefold())

def buscar_bares(termino: str = "", barrio: str = "") -> list[dict]:
    """Devuelve los bares cuyo nombre contiene el término.

    La comparación ignora mayúsculas y minúsculas.
    """
    
    termino = normalizar_texto(termino)
    resultados = []
    
    for bar in BARES:
        if barrio and bar["barrio"] != barrio:

            continue

        nombre = normalizar_texto(bar["nombre"])
        especialidad = normalizar_texto(bar.get("especialidad", ""))
        if termino and termino not in nombre and termino not in especialidad:
            continue

        # Si llega aquí, el bar pasó todos los filtros activos
        resultados.append(bar)
    return resultados



def bares_por_barrio(barrio):

    resultado = []

    for bar in BARES:
        if bar.get('barrio') == barrio:
            resultado.append(bar)
    return resultado        


      


