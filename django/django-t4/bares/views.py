from django.shortcuts import render
from django.shortcuts import redirect
from django.http import HttpResponse
from django.utils.html import escape
from django.http import HttpResponse, HttpResponseNotFound
from bares import datos
from django.http import Http404
from django.http import HttpResponseNotAllowed


BARRIOS = ["La Viña", "El Pópulo", "Santa María"]
UN_MES = 60 * 60 * 24 * 30  # en segundos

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

def leer_visitas(request):

    try:
        visitas = int(request.COOKIES.get("visitas", "0"))
    except ValueError:
        visitas = 0
    
    if visitas < 0:
        visitas = 0

    return visitas    

def portada(request):

    barrio= request.COOKIES.get("barrio", "")

    if barrio not in BARRIOS:
        #la cookie viene del cliente, puede faltar o traer lo q sea
        barrio = ""

    visitas = leer_visitas(request) + 1      


    contexto = {
        "bares": datos.listar_bares(),
        # el cálculo vive en la vista y la plantilla solo lo recorre
        "barrios": BARRIOS,
        "barrio": barrio,
        "bares_barrio": datos.bares_por_barrio(barrio),
        "visitas": visitas,
    }

    respuesta = render(request, "bares/portada.html", contexto)

    respuesta.set_cookie("visitas", str(visitas), max_age=UN_MES,
                        httponly=True, samesite="Lax")
    
    return respuesta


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
            request.session["ultima_sugerencia"] = valores["nombre"]
            return redirect("sugerencia_enviada")

        
    contexto = {
        "valores": valores,       
        "errores": errores,      
        "resumen": resumen,      
        "barrios": BARRIOS,  
    }

    return render(request, "bares/sugerir.html", contexto) 


def sugerencia_enviada(request):
    contexto = {"nombre": request.session.get("ultima_sugerencia", "")}
    return render(request, "bares/sugerencia_enviada.html", contexto)


def detalle(request, pk):
    
    bar = datos.obtener_bar(pk)
    
    if bar is None:
        #return HttpResponseNotFound("No hay ningún bar con ese identificador.")
        raise Http404("No hay ningún bar con ese identificador.")

    favoritos = request.session.get("favoritos", [])
    contexto = {"bar": bar, "es_favorito": pk in favoritos}

    return render(request, "bares/detalle.html", contexto)


def alternar_favorito(request, pk):

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    if datos.obtener_bar(pk) is None:    
        raise Http404("No hay ningún bar con ese identificador.")

    
    favoritos = request.session.get("favoritos", [])
    if pk in favoritos:     
        favoritos.remove(pk)
    else:    
        favoritos.append(pk)
    
    request.session["favoritos"] = favoritos
    return redirect("detalle", pk=pk)



def favoritos(request):
    
    bares = []
    
    for identificador in request.session.get("favoritos", []):    
        bar = datos.obtener_bar(identificador)
        
        if bar is not None:  
            bares.append(bar)
    
    return render(request, "bares/favoritos.html", {"bares": bares})


# Act 3 del punto 4 del temario
# Respuesta: captura solo pk, el identificador del bar q es un numero entero
# plato/ aporta solo direccion para q django sepa que ejecutar
def plato(request, pk):
    # pk llega ya como número entero porque la ruta usa <int:pk>
    return HttpResponse(f"El plato estrella del bar {pk}")    


def elegir_barrio(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    barrio = request.POST.get("barrio", "")
    respuesta = redirect("portada")

    if barrio in BARRIOS:
        respuesta.set_cookie("barrio", barrio, max_age=UN_MES,
                            httponly=True, samesite="Lax")
    else:
        respuesta.delete_cookie("barrio")
    return respuesta  