from flask import Flask, request, Response
import xml.etree.ElementTree as ET
from datetime import datetime
import os

app = Flask(__name__)

class Recurso:
    def __init__(self, id_recurso, nombre_recurso, abreviatura_recurso, tipo_recurso, color_hexadecimal):
        self.id = id_recurso
        self.nombre = nombre_recurso
        self.abreviatura = abreviatura_recurso
        self.tipo = tipo_recurso
        self.color = color_hexadecimal

class Categoria:
    def __init__(self, id_categoria, nombre_categoria):
        self.id = id_categoria
        self.nombre = nombre_categoria
        self.configuraciones = []

class Configuracion:
    def __init__(self, nombre_configuracion, descripcion_configuracion):
        self.nombre = nombre_configuracion
        self.descripcion = descripcion_configuracion
        self.recursos = []

class RecursoConfiguracion:
    def __init__(self, id_recurso, cantidad_recurso):
        self.id_recurso = id_recurso
        self.cantidad = cantidad_recurso

class Cliente:
    def __init__(self, nit, nombre, correo_electronico, clave):
        self.nit = nit
        self.nombre = nombre
        self.correo = correo_electronico
        self.clave = clave
        self.instancias = []

class Instancia:
    def __init__(self, nombre_instancia, nombre_categoria, nombre_configuracion):
        self.nombre = nombre_instancia
        self.nombre_categoria = nombre_categoria
        self.nombre_configuracion = nombre_configuracion
        self.fecha_inicio = None
        self.fecha_final = None
        self.estado = "Active"
        self.consumos = []

class Consumo:
    def __init__(self, nit_cliente, nombre_instancia, tiempo_consumido):
        self.nit_cliente = nit_cliente
        self.nombre_instancia = nombre_instancia
        self.tiempo_consumido = tiempo_consumido
        self.fecha_hora = datetime.now()

recursos = []
categorias = []
clientes = []
consumos = []

@app.route('/consultarDatos', methods=['GET'])
def consultar_datos():
    return Response("OK", mimetype='text/plain')

@app.route('/crearRecurso', methods=['POST'])
def crear_recurso():
    return Response("OK", mimetype='text/plain')

@app.route('/crearCategoria', methods=['POST'])
def crear_categoria():
    return Response("OK", mimetype='text/plain')

@app.route('/crearConfiguracion', methods=['POST'])
def crear_configuracion():
    return Response("OK", mimetype='text/plain')

@app.route('/crearCliente', methods=['POST'])
def crear_cliente():
    return Response("OK", mimetype='text/plain')

@app.route('/crearInstancia', methods=['POST'])
def crear_instancia():
    return Response("OK", mimetype='text/plain')

@app.route('/generarFactura', methods=['POST'])
def generar_factura():
    return Response("OK", mimetype='text/plain')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
