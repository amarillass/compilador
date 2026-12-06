import ply.yacc as yacc
from lexer import tokens, lexer


# Documento y lista de registros.
def p_documento(p):
    'documento : abre_lista fin_documento'
    p[0] = (f'inventario[{p[2][0]}]'
            '{sku,almacen,nombre,categoria,existencia,ubicacion.pasillo,ubicacion.estante}:\n'
            + p[2][1])


def p_fin_documento_uno(p):
    'fin_documento : registro cierra_lista'
    p[0] = (1, p[1][0] + '\n', [p[1][1]])


def p_fin_documento_varios(p):
    'fin_documento : registro resto_documento'
    if p[1][1] is not None and p[1][1] in p[2][2]:
        raise ValueError(f'Llave compuesta duplicada: {p[1][1]}')
    p[0] = (1 + p[2][0], p[1][0] + '\n' + p[2][1],
            [p[1][1]] + p[2][2])


def p_resto_documento(p):
    'resto_documento : coma fin_documento'
    p[0] = p[2]


# Cada registro produce una fila plana y su llave compuesta.
def p_registro(p):
    'registro : abre_objeto fin_registro'
    sku = p[2].get('sku', '""')
    almacen = p[2].get('almacen', '""')
    nombre = p[2].get('nombre', '""')
    categoria = p[2].get('categoria', '""')
    existencia = p[2].get('existencia', '""')
    ubicacion = p[2].get('ubicacion', {})
    pasillo = ubicacion.get('pasillo', '""')
    estante = ubicacion.get('estante', '""')
    fila = (sku + ',' + almacen + ',' + nombre + ',' + categoria + ','
            + existencia + ',' + pasillo + ',' + estante)
    llave = None
    if sku != '""' and almacen != '""':
        llave = (sku, almacen)
    p[0] = (fila, llave)


def p_registro_vacio(p):
    'registro : abre_objeto cierra_objeto'
    p[0] = ('"","","","","","",""', None)


def p_fin_registro_uno(p):
    'fin_registro : campo cierra_objeto'
    p[0] = {p[1][0]: p[1][1]}


def p_fin_registro_varios(p):
    'fin_registro : campo resto_campos'
    if p[1][0] in p[2]:
        raise ValueError(f'Llave duplicada: {p[1][0]}')
    p[0] = p[2]
    p[0][p[1][0]] = p[1][1]


def p_resto_campos(p):
    'resto_campos : coma fin_registro'
    p[0] = p[2]


# Campos permitidos del inventario.
def p_campo_sku(p):
    'campo : clave_sku texto'
    p[0] = (p[1], p[2])


def p_campo_almacen(p):
    'campo : clave_almacen texto'
    p[0] = (p[1], p[2])


def p_campo_nombre(p):
    'campo : clave_nombre texto'
    p[0] = (p[1], p[2])


def p_campo_categoria(p):
    'campo : clave_categoria texto'
    p[0] = (p[1], p[2])


def p_campo_existencia(p):
    'campo : clave_existencia cantidad'
    p[0] = (p[1], p[2])


def p_campo_ubicacion(p):
    'campo : clave_ubicacion objeto_ubicacion'
    p[0] = (p[1], p[2])


def p_campo_ubicacion_vacia(p):
    'campo : clave_ubicacion vacio'
    p[0] = (p[1], {})


# Objeto anidado de ubicación.
def p_objeto_ubicacion(p):
    'objeto_ubicacion : abre_objeto fin_ubicacion'
    p[0] = p[2]


def p_objeto_ubicacion_vacio(p):
    'objeto_ubicacion : abre_objeto cierra_objeto'
    p[0] = {}


def p_fin_ubicacion_uno(p):
    'fin_ubicacion : campo_ubicacion cierra_objeto'
    p[0] = {p[1][0]: p[1][1]}


def p_fin_ubicacion_varios(p):
    'fin_ubicacion : campo_ubicacion resto_ubicacion'
    if p[1][0] in p[2]:
        raise ValueError(f'Llave duplicada en ubicación: {p[1][0]}')
    p[0] = p[2]
    p[0][p[1][0]] = p[1][1]


def p_resto_ubicacion(p):
    'resto_ubicacion : coma fin_ubicacion'
    p[0] = p[2]


def p_campo_pasillo(p):
    'campo_ubicacion : clave_pasillo texto'
    p[0] = (p[1], p[2])


def p_campo_estante(p):
    'campo_ubicacion : clave_estante texto'
    p[0] = (p[1], p[2])


# Cada clave se une con los dos puntos.
def p_claves(p):
    '''clave_sku : k_sku dos_puntos
       clave_almacen : k_almacen dos_puntos
       clave_nombre : k_nombre dos_puntos
       clave_categoria : k_categoria dos_puntos
       clave_existencia : k_existencia dos_puntos
       clave_ubicacion : k_ubicacion dos_puntos
       clave_pasillo : k_pasillo dos_puntos
       clave_estante : k_estante dos_puntos'''
    p[0] = p[1]


# Variables que representan un solo terminal.
def p_terminales(p):
    '''abre_lista : CORCHETE_IZQ
       cierra_lista : CORCHETE_DER
       abre_objeto : LLAVE_IZQ
       cierra_objeto : LLAVE_DER
       coma : COMA
       dos_puntos : DOS_PUNTOS
       k_sku : K_SKU
       k_almacen : K_ALMACEN
       k_nombre : K_NOMBRE
       k_categoria : K_CATEGORIA
       k_existencia : K_EXISTENCIA
       k_ubicacion : K_UBICACION
       k_pasillo : K_PASILLO
       k_estante : K_ESTANTE
       vacio : VACIO'''
    p[0] = p[1]


# Una palabra que coincide con una clave también puede ser un valor de texto.
def p_texto(p):
    '''texto : CADENA
             | VACIO
             | K_SKU
             | K_ALMACEN
             | K_NOMBRE
             | K_CATEGORIA
             | K_EXISTENCIA
             | K_UBICACION
             | K_PASILLO
             | K_ESTANTE'''
    p[0] = p[1]


def p_cantidad(p):
    '''cantidad : NUMERO
                | VACIO'''
    p[0] = p[1]


def p_error(p):
    if p is None:
        raise SyntaxError('El JSON terminó antes de completar la estructura')
    raise SyntaxError(f'Token inesperado: {p.type} ({p.value!r}) en posición {p.lexpos}')


parser = yacc.yacc(start='documento', write_tables=False, debug=False)

if __name__ == '__main__':
    with open('inventario.json', 'r', encoding='utf-8') as archivo:
        entrada = archivo.read()

    resultado = parser.parse(entrada, lexer=lexer)

    with open('salida.txt', 'w', encoding='utf-8') as archivo:
        archivo.write(resultado)

    print('JSON válido. Salida generada en salida.txt')
    print(resultado)
