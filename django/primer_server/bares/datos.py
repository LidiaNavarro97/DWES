import json
from pathlib import Path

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


def buscar_bares(termino: str) -> list[dict]:
    """Devuelve los bares cuyo nombre contiene el término.

    La comparación ignora mayúsculas y minúsculas.
    """
    
    termino = termino.casefold()
    resultados = []
    
    for bar in BARES:
        if termino in bar["nombre"]:
            resultados.append(bar)
    return resultados   

def normalizar_texto(texto):
    return texto.casefold().normalize()


def bares_por_barrio(barrio):

    resultado = []

    for bar in BARES:
        if bar.get('barrio') == barrio:
            resultado.append(bar)
    return resultado        

