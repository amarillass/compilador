import ply.lex as lex


tokens = (
    "K_SKU",
    "K_ALMACEN",
    "K_NOMBRE",
    "K_CATEGORIA",
    "K_EXISTENCIA",
    "K_UBICACION",
    "K_PASILLO",
    "K_ESTANTE",
    "CADENA",
    "NUMERO",
)

literals = "{}[]:,"


t_ignore = " \t\r\n"


def t_K_UBICACION(token):
    r'"ubicacion"'
    token.value = "ubicacion"
    return token


def t_K_EXISTENCIA(token):
    r'"existencia"'
    token.value = "existencia"
    return token


def t_K_CATEGORIA(token):
    r'"categoria"'
    token.value = "categoria"
    return token


def t_K_ALMACEN(token):
    r'"almacen"'
    token.value = "almacen"
    return token


def t_K_PASILLO(token):
    r'"pasillo"'
    token.value = "pasillo"
    return token


def t_K_ESTANTE(token):
    r'"estante"'
    token.value = "estante"
    return token


def t_K_NOMBRE(token):
    r'"nombre"'
    token.value = "nombre"
    return token


def t_K_SKU(token):
    r'"sku"'
    token.value = "sku"
    return token


def t_CADENA(token):
    r'"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ _.-]*"'
    token.value = token.value[1:-1]
    return token


def t_NUMERO(token):
    r"[0-9]+"
    return token


def t_error(token):
    raise SyntaxError(
        "Carácter no válido en el JSON: {!r} en posición {}".format(
            token.value[0], token.lexpos
        )
    )


def crear_lexer():
    return lex.lex()


if __name__ == "__main__":
    import sys

    nombre_archivo = sys.argv[1] if len(sys.argv) > 1 else "inventario.json"
    with open(nombre_archivo, "r", encoding="utf-8") as archivo:
        contenido = archivo.read()

    analizador = crear_lexer()
    analizador.input(contenido)
    while True:
        token = analizador.token()
        if token is None:
            break
        print("{}: {}".format(token.type, token.value))
