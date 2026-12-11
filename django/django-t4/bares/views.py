from django.shortcuts import render
from django.shortcuts import redirect
from django.http import HttpResponse
from django.utils.html import escape
from django.http import HttpResponse, HttpResponseNotFound
from bares import datos
from django.http import Http404

BARRIOS = ["La Viña", "El Pópulo", "Santa María"]

#Act 2 del punto 5 del temario:
# Contar cuantos bares hay en cada barrio

def contar_por_barrio(bares):
    conteo = {} 
    for bar in bares:
        barrio = bar["barrio"]
        # conteo.get(barrio, 0) significa q si el barrio aún no está empieza en 0
        # y le suma 1 por cada bar que encuentra
        conteo[barrio] = conteo.get(barrio, 0) + 1
    return conteo


#Act 1 del punto 4 del temario:
# Respuesta: aparece 127.0.0.1 porque REMOTE_ADDR es la ip de quien hace la peticion osea el cliente
# en mi ordenador, el cliente q es el navegador y el servidor django estan en la misma maquina entonces usa la local 
def inspector(request):
    return HttpResponse(
        f"method: {request.method}\n" # get o post
        f"path:   {request.path}\n" # la ruta pedida
        f"GET:    {dict(request.GET)}\n" # los parámetros de la URL
        f"navegador: {request.headers.get('User-Agent', 'desconocido')}\n"
        f"IP cliente: {request.META.get('REMOTE_ADDR', 'desconocida')}\n" # REMOTE_ADDR es la IP del cliente
        f"Host: {request.headers.get('Host', 'desconocido')}\n", # Host es la dirección y puerto a los que se pidió la página
        content_type="text/plain; charset=utf-8"
    )


# Create yout views here.

def portada(request):
    
    contexto = {
        "bares": datos.listar_bares(),
        # el cálculo vive en la vista y la plantilla solo lo recorre
        "conteo": contar_por_barrio(datos.listar_bares()),
    }
    return render(request, "bares/portada.html", contexto)


def portada_antigua(request):
    # redirect("portada") busca la ruta con name="portada" y manda a esa URL
    # permanent=True hace que la respuesta sea un 301 permanente en vez de un 302
    return redirect("portada", permanent=True)


def listado(request):
    
    contexto = {"bares": datos.listar_bares()}  
    return render(request, "bares/listado.html", contexto)

# Act 1 del punto 9 del temario:
# No procede aplicar PRG a la búsqueda, porque la respuesta del GET
# es la propia página de resultados y recargarla solo repite un GET, que no
# cambia nada en el servidor ni duplica ningún dato. PRG existe para proteger
# las operaciones que modifican algo (como el POST de sugerir), y aquí no hay
# nada que proteger

# Act 2 del punto 4 del temario
def buscar(request):

    q = request.GET.get("q", "").strip()
    barrio = request.GET.get("barrio", "").strip()

    resultados = datos.buscar_bares(q, barrio)

    contexto = {
        "resultados": resultados,
        "q": q, # para rellenar el campo de texto
        "barrio": barrio, # para dejar marcado el barrio elegido
        "barrios": datos.listar_barrios(), # para pintar las opciones del <select>
    }
    return render(request, "bares/buscar.html", contexto)



def validar_sugerencia(valores):
    """Devuelve la lista de errores de una sugerencia; vacía si es válida."""
    
    errores = []
        
    if valores["nombre"] == "":            
        errores.append("Escribe el nombre del bar.")

    if valores["barrio"] not in BARRIOS:
        errores.append("Elige un barrio de la lista.")
        
    try:
        precio = float(valores["precio"].replace(",", ".")) 
    except ValueError: 
        precio = None
        
    if precio is None or not 1 <= precio <= 100:            
        errores.append("El precio medio debe ser un número entre 1 y 100.")
  
    return errores


def sugerir(request):
    valores = {"nombre": "", "barrio": "", "precio": "", "comentario": ""}   
    errores = []  
    resumen = None
 
    if request.method == "POST":   
        valores["nombre"] = request.POST.get("nombre", "").strip()      
        valores["barrio"] = request.POST.get("barrio", "").strip()      
        valores["precio"] = request.POST.get("precio", "").strip()      
        valores["comentario"] = request.POST.get("comentario", "").strip()

        errores = validar_sugerencia(valores)

            
        if not errores:
            #exito: no dibujamos nada en la vista de sugerir, la mandamos a otra URL 
            return redirect("sugerencia_enviada")

        
    contexto = {
        "valores": valores,       
        "errores": errores,      
        "resumen": resumen,      
        "barrios": BARRIOS,  
    }

    return render(request, "bares/sugerir.html", contexto) 

def sugerencia_enviada(request):
    return render(request, "bares/sugerencia_enviada.html")


def detalle(request, pk):
    
    bar = datos.obtener_bar(pk)
    
    if bar is None:
        #return HttpResponseNotFound("No hay ningún bar con ese identificador.")
        raise Http404("No hay ningún bar con ese identificador.")
    return render(request, "bares/detalle.html", {"bar": bar})


# Act 3 del punto 4 del temario
# Respuesta: captura solo pk, el identificador del bar q es un numero entero
# plato/ aporta solo direccion para q django sepa que ejecutar
def plato(request, pk):
    # pk llega ya como número entero porque la ruta usa <int:pk>
    return HttpResponse(f"El plato estrella del bar {pk}")    


