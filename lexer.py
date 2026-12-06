import ply.lex as lex

tokens = (
    'K_SKU', 'K_ALMACEN', 'K_NOMBRE', 'K_CATEGORIA',
    'K_EXISTENCIA', 'K_UBICACION', 'K_PASILLO', 'K_ESTANTE',
    'CADENA', 'VACIO', 'NUMERO',
    'CORCHETE_IZQ', 'CORCHETE_DER', 'LLAVE_IZQ', 'LLAVE_DER',
    'COMA', 'DOS_PUNTOS'
)

t_CORCHETE_IZQ = r'\['
t_CORCHETE_DER = r'\]'
t_LLAVE_IZQ = r'\{'
t_LLAVE_DER = r'\}'
t_COMA = r','
t_DOS_PUNTOS = r':'
t_ignore = ' \t\r\n'


def t_K_SKU(t):
    r'"sku"'
    t.value = 'sku'
    return t


def t_K_ALMACEN(t):
    r'"almacen"'
    t.value = 'almacen'
    return t


def t_K_NOMBRE(t):
    r'"nombre"'
    t.value = 'nombre'
    return t


def t_K_CATEGORIA(t):
    r'"categoria"'
    t.value = 'categoria'
    return t


def t_K_EXISTENCIA(t):
    r'"existencia"'
    t.value = 'existencia'
    return t


def t_K_UBICACION(t):
    r'"ubicacion"'
    t.value = 'ubicacion'
    return t


def t_K_PASILLO(t):
    r'"pasillo"'
    t.value = 'pasillo'
    return t


def t_K_ESTANTE(t):
    r'"estante"'
    t.value = 'estante'
    return t


def t_VACIO(t):
    r'""'
    return t


def t_CADENA(t):
    r'"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ _.-]+"'
    t.value = t.value[1:-1]
    return t


def t_NUMERO(t):
    r'0|[1-9][0-9]*'
    return t


def t_error(t):
    raise SyntaxError(f'Carácter no válido: {t.value[0]!r} en posición {t.lexpos}')


lexer = lex.lex()

if __name__ == '__main__':
    with open('inventario.json', 'r', encoding='utf-8') as archivo:
        entrada = archivo.read()

    lexer.input(entrada)
    for token in lexer:
        print(token.type, ':', token.value)
