import argparse
from pathlib import Path

import ply.yacc as yacc

from lexer import tokens, crear_lexer


def p_documento(p):
    """documento : '[' registros ']'"""
    p[0] = p[2]


def p_registros_uno(p):
    """registros : registro"""
    p[0] = [p[1]]


def p_registros_varios(p):
    """registros : registros ',' registro"""
    p[1].append(p[3])
    p[0] = p[1]


def p_registro_con_campos(p):
    """registro : '{' campos '}'"""
    registro = {
        "sku": "",
        "almacen": "",
        "nombre": "",
        "categoria": "",
        "existencia": "",
        "ubicacion": {"pasillo": "", "estante": ""},
    }
    llaves_vistas = set()
    llaves_ubicacion_vistas = set()

    for llave, valor in p[2]:
        if llave in llaves_vistas:
            raise ValueError("La llave {} está duplicada".format(llave))
        llaves_vistas.add(llave)

        if llave == "ubicacion":
            for llave_interna, valor_interno in valor:
                if llave_interna in llaves_ubicacion_vistas:
                    raise ValueError(
                        "La llave ubicacion.{} está duplicada".format(llave_interna)
                    )
                llaves_ubicacion_vistas.add(llave_interna)
                registro["ubicacion"][llave_interna] = valor_interno
        else:
            registro[llave] = valor

    p[0] = registro


def p_registro_vacio(p):
    """registro : '{' '}'"""
    p[0] = {
        "sku": "",
        "almacen": "",
        "nombre": "",
        "categoria": "",
        "existencia": "",
        "ubicacion": {"pasillo": "", "estante": ""},
    }


def p_campos_uno(p):
    """campos : campo"""
    p[0] = [p[1]]


def p_campos_varios(p):
    """campos : campos ',' campo"""
    p[1].append(p[3])
    p[0] = p[1]


def p_campo_sku(p):
    """campo : K_SKU ':' texto"""
    p[0] = ("sku", p[3])


def p_campo_almacen(p):
    """campo : K_ALMACEN ':' texto"""
    p[0] = ("almacen", p[3])


def p_campo_nombre(p):
    """campo : K_NOMBRE ':' texto"""
    p[0] = ("nombre", p[3])


def p_campo_categoria(p):
    """campo : K_CATEGORIA ':' texto"""
    p[0] = ("categoria", p[3])


def p_campo_existencia(p):
    """campo : K_EXISTENCIA ':' cantidad"""
    p[0] = ("existencia", p[3])


def p_campo_ubicacion(p):
    """campo : K_UBICACION ':' objeto_ubicacion"""
    p[0] = ("ubicacion", p[3])


def p_objeto_ubicacion_campos(p):
    """objeto_ubicacion : '{' campos_ubicacion '}'"""
    p[0] = p[2]


def p_objeto_ubicacion_vacio(p):
    """objeto_ubicacion : '{' '}'"""
    p[0] = []


def p_campos_ubicacion_uno(p):
    """campos_ubicacion : campo_ubicacion"""
    p[0] = [p[1]]


def p_campos_ubicacion_varios(p):
    """campos_ubicacion : campos_ubicacion ',' campo_ubicacion"""
    p[1].append(p[3])
    p[0] = p[1]


def p_campo_pasillo(p):
    """campo_ubicacion : K_PASILLO ':' texto"""
    p[0] = ("pasillo", p[3])


def p_campo_estante(p):
    """campo_ubicacion : K_ESTANTE ':' texto"""
    p[0] = ("estante", p[3])


def p_texto_cadena(p):
    """texto : CADENA"""
    p[0] = p[1]


def p_texto_llave(p):
    """texto : K_SKU
             | K_ALMACEN
             | K_NOMBRE
             | K_CATEGORIA
             | K_EXISTENCIA
             | K_UBICACION
             | K_PASILLO
             | K_ESTANTE"""
    p[0] = p[1]


def p_cantidad_numero(p):
    """cantidad : NUMERO"""
    p[0] = p[1]


def p_cantidad_vacia(p):
    """cantidad : CADENA"""
    p[0] = p[1]


def p_error(token):
    if token is None:
        raise SyntaxError("El JSON terminó antes de completar la estructura")
    raise SyntaxError(
        "Token inesperado {} ({!r}) en línea {}".format(
            token.type, token.value, token.lineno
        )
    )


def crear_parser():
    return yacc.yacc(start="documento", write_tables=False, debug=False)


def celda(valor):
    if valor == "":
        return '""'
    return str(valor)


def convertir_a_toon(registros):
    columnas = (
        "sku",
        "almacen",
        "nombre",
        "categoria",
        "existencia",
        "ubicacion.pasillo",
        "ubicacion.estante",
    )
    lineas = [
        "inventario[{}]{{{}}}:".format(len(registros), ",".join(columnas))
    ]

    for registro in registros:
        valores = (
            registro["sku"],
            registro["almacen"],
            registro["nombre"],
            registro["categoria"],
            registro["existencia"],
            registro["ubicacion"]["pasillo"],
            registro["ubicacion"]["estante"],
        )
        lineas.append(",".join(celda(valor) for valor in valores))

    return "\n".join(lineas) + "\n"


def main():
    carpeta = Path(__file__).resolve().parent
    argumentos = argparse.ArgumentParser(
        description="Valida el JSON de inventario y genera su formato plano."
    )
    argumentos.add_argument(
        "entrada",
        nargs="?",
        default=str(carpeta / "inventario.json"),
        help="archivo JSON a procesar",
    )
    argumentos.add_argument(
        "-o",
        "--salida",
        default=str(carpeta / "salida.txt"),
        help="archivo TXT de salida",
    )
    opciones = argumentos.parse_args()

    with open(opciones.entrada, "r", encoding="utf-8") as archivo:
        contenido = archivo.read()

    registros = crear_parser().parse(contenido, lexer=crear_lexer())
    if registros is None:
        raise ValueError("No se pudo analizar el archivo de entrada")

    llaves_compuestas = set()
    for registro in registros:
        sku = registro["sku"]
        almacen = registro["almacen"]
        if sku != "" and almacen != "":
            llave_compuesta = (sku, almacen)
            if llave_compuesta in llaves_compuestas:
                raise ValueError(
                    "Llave compuesta duplicada: sku={}, almacen={}".format(
                        sku, almacen
                    )
                )
            llaves_compuestas.add(llave_compuesta)

    resultado = convertir_a_toon(registros)
    with open(opciones.salida, "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(resultado)

    print("JSON válido: {} registros procesados.".format(len(registros)))
    print("Salida generada en: {}".format(opciones.salida))


if __name__ == "__main__":
    main()
