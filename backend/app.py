from flask import Flask, request, Response
import xml.etree.ElementTree as ET
from datetime import datetime
import re

app = Flask(__name__)

class Recurso:
    def __init__(self, id_recurso, nombre, abreviatura, metrica, valorXhora):
        self.id = id_recurso
        self.nombre = nombre
        self.abreviatura = abreviatura
        self.metrica = metrica
        self.valorXhora = valorXhora

class Categoria:
    def __init__(self, id_categoria, nombre, descripcion, cargaTrabajo):
        self.id = id_categoria
        self.nombre = nombre
        self.descripcion = descripcion
        self.cargaTrabajo = cargaTrabajo

class Configuracion:
    def __init__(self, id_config, nombre, descripcion, categoria_id):
        self.id = id_config
        self.nombre = nombre
        self.descripcion = descripcion
        self.categoria_id = categoria_id
        self.recursos = []

class RecursoConfiguracion:
    def __init__(self, recurso_id, cantidad):
        self.recurso_id = recurso_id
        self.cantidad = cantidad

class Cliente:
    def __init__(self, nit, nombre, usuario, clave, correo):
        self.nit = nit
        self.nombre = nombre
        self.usuario = usuario
        self.clave = clave
        self.correo = correo

class Instancia:
    def __init__(self, id_instancia, cliente_nit, nombre, descripcion, configuracion_id, fechaInicio, fechaFinal, estado):
        self.id = id_instancia
        self.cliente_nit = cliente_nit
        self.nombre = nombre
        self.descripcion = descripcion
        self.configuracion_id = configuracion_id
        self.fechaInicio = fechaInicio
        self.fechaFinal = fechaFinal
        self.estado = estado

class Consumo:
    def __init__(self, instancia_id, fechaHora, tiempo):
        self.instancia_id = instancia_id
        self.fechaHora = fechaHora
        self.tiempo = tiempo

recursos = []
categorias = []
configuraciones = []
clientes = []
instancias = []
consumos = []

def validar_fecha(fecha_str):
    patron = r'^\d{2}/\d{2}/\d{4}$'
    if not re.match(patron, fecha_str):
        return False
    try:
        datetime.strptime(fecha_str, '%d/%m/%Y')
        return True
    except:
        return False

def validar_fecha_hora(fecha_hora_str):
    patron = r'^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$'
    if not re.match(patron, fecha_hora_str):
        return False
    try:
        datetime.strptime(fecha_hora_str, '%d/%m/%Y %H:%M')
        return True
    except:
        return False

def validar_nit(nit):
    patron = r'^\d{1,9}-[0-9K]$'
    return re.match(patron, nit) is not None

def crear_respuesta_xml(mensaje, estado='OK'):
    root = ET.Element('respuesta')
    ET.SubElement(root, 'estado').text = estado
    ET.SubElement(root, 'mensaje').text = mensaje
    return Response(ET.tostring(root, encoding='unicode'), mimetype='application/xml')

@app.route('/')
def index():
    return crear_respuesta_xml('API Tecnologias Chapinas S.A. - Servicio 2')

@app.route('/consultarDatos', methods=['GET'])
def consultar_datos():
    root = ET.Element('datos')
    
    recursos_elem = ET.SubElement(root, 'recursos')
    for recurso in recursos:
        recurso_elem = ET.SubElement(recursos_elem, 'recurso')
        ET.SubElement(recurso_elem, 'id').text = str(recurso.id)
        ET.SubElement(recurso_elem, 'nombre').text = recurso.nombre
        ET.SubElement(recurso_elem, 'abreviatura').text = recurso.abreviatura
        ET.SubElement(recurso_elem, 'metrica').text = recurso.metrica
        ET.SubElement(recurso_elem, 'valorXhora').text = str(recurso.valorXhora)
    
    categorias_elem = ET.SubElement(root, 'categorias')
    for categoria in categorias:
        categoria_elem = ET.SubElement(categorias_elem, 'categoria')
        ET.SubElement(categoria_elem, 'id').text = str(categoria.id)
        ET.SubElement(categoria_elem, 'nombre').text = categoria.nombre
        ET.SubElement(categoria_elem, 'descripcion').text = categoria.descripcion
        ET.SubElement(categoria_elem, 'cargaTrabajo').text = categoria.cargaTrabajo
    
    configuraciones_elem = ET.SubElement(root, 'configuraciones')
    for config in configuraciones:
        config_elem = ET.SubElement(configuraciones_elem, 'configuracion')
        ET.SubElement(config_elem, 'id').text = str(config.id)
        ET.SubElement(config_elem, 'nombre').text = config.nombre
        ET.SubElement(config_elem, 'descripcion').text = config.descripcion
        ET.SubElement(config_elem, 'categoria_id').text = str(config.categoria_id)
        
        recursos_config = ET.SubElement(config_elem, 'recursos')
        for rec_config in config.recursos:
            recurso_obj = next((r for r in recursos if r.id == rec_config.recurso_id), None)
            if recurso_obj:
                recurso_elem = ET.SubElement(recursos_config, 'recurso')
                ET.SubElement(recurso_elem, 'id').text = str(recurso_obj.id)
                ET.SubElement(recurso_elem, 'nombre').text = recurso_obj.nombre
                ET.SubElement(recurso_elem, 'cantidad').text = str(rec_config.cantidad)
    
    clientes_elem = ET.SubElement(root, 'clientes')
    for cliente in clientes:
        cliente_elem = ET.SubElement(clientes_elem, 'cliente')
        ET.SubElement(cliente_elem, 'nit').text = cliente.nit
        ET.SubElement(cliente_elem, 'nombre').text = cliente.nombre
        ET.SubElement(cliente_elem, 'usuario').text = cliente.usuario
        ET.SubElement(cliente_elem, 'correo').text = cliente.correo
    
    instancias_elem = ET.SubElement(root, 'instancias')
    for instancia in instancias:
        instancia_elem = ET.SubElement(instancias_elem, 'instancia')
        ET.SubElement(instancia_elem, 'id').text = str(instancia.id)
        ET.SubElement(instancia_elem, 'cliente_nit').text = instancia.cliente_nit
        ET.SubElement(instancia_elem, 'nombre').text = instancia.nombre
        ET.SubElement(instancia_elem, 'descripcion').text = instancia.descripcion
        ET.SubElement(instancia_elem, 'configuracion_id').text = str(instancia.configuracion_id)
        ET.SubElement(instancia_elem, 'fechaInicio').text = instancia.fechaInicio
        if instancia.fechaFinal:
            ET.SubElement(instancia_elem, 'fechaFinal').text = instancia.fechaFinal
        ET.SubElement(instancia_elem, 'estado').text = instancia.estado
    
    consumos_elem = ET.SubElement(root, 'consumos')
    for consumo in consumos:
        consumo_elem = ET.SubElement(consumos_elem, 'consumo')
        ET.SubElement(consumo_elem, 'idInstancia').text = str(consumo.instancia_id)
        ET.SubElement(consumo_elem, 'fechaHora').text = consumo.fechaHora
        ET.SubElement(consumo_elem, 'tiempo').text = str(consumo.tiempo)
    
    return Response(ET.tostring(root, encoding='unicode'), mimetype='application/xml')

@app.route('/crearRecurso', methods=['POST'])
def crear_recurso():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        id_recurso = len(recursos) + 1
        nombre = root.find('nombre').text
        abreviatura = root.find('abreviatura').text
        metrica = root.find('metrica').text
        valorXhora = float(root.find('valorXhora').text)
        
        nuevo_recurso = Recurso(id_recurso, nombre, abreviatura, metrica, valorXhora)
        recursos.append(nuevo_recurso)
        
        return crear_respuesta_xml(f'Recurso {nombre} creado exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al crear recurso: {str(e)}', 'ERROR')

@app.route('/crearCategoria', methods=['POST'])
def crear_categoria():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        id_categoria = len(categorias) + 1
        nombre = root.find('nombre').text
        descripcion = root.find('descripcion').text
        cargaTrabajo = root.find('cargaTrabajo').text
        
        nueva_categoria = Categoria(id_categoria, nombre, descripcion, cargaTrabajo)
        categorias.append(nueva_categoria)
        
        return crear_respuesta_xml(f'Categoria {nombre} creada exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al crear categoria: {str(e)}', 'ERROR')

@app.route('/crearConfiguracion', methods=['POST'])
def crear_configuracion():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        id_config = len(configuraciones) + 1
        nombre = root.find('nombre').text
        descripcion = root.find('descripcion').text
        categoria_id = int(root.find('categoria_id').text)
        
        nueva_config = Configuracion(id_config, nombre, descripcion, categoria_id)
        
        recursos_elem = root.find('recursos')
        if recursos_elem is not None:
            for recurso in recursos_elem.findall('recurso'):
                recurso_id = int(recurso.find('id').text)
                cantidad = int(recurso.find('cantidad').text)
                nueva_config.recursos.append(RecursoConfiguracion(recurso_id, cantidad))
        
        configuraciones.append(nueva_config)
        
        return crear_respuesta_xml(f'Configuracion {nombre} creada exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al crear configuracion: {str(e)}', 'ERROR')

@app.route('/crearCliente', methods=['POST'])
def crear_cliente():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        nit = root.find('nit').text
        nombre = root.find('nombre').text
        usuario = root.find('usuario').text
        clave = root.find('clave').text
        correo = root.find('correo').text
        
        if not validar_nit(nit):
            return crear_respuesta_xml('NIT invalido. Formato: 0-9 digitos seguido de guion y digito o K', 'ERROR')
        
        nuevo_cliente = Cliente(nit, nombre, usuario, clave, correo)
        clientes.append(nuevo_cliente)
        
        return crear_respuesta_xml(f'Cliente {nombre} creado exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al crear cliente: {str(e)}', 'ERROR')

@app.route('/crearInstancia', methods=['POST'])
def crear_instancia():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        id_instancia = len(instancias) + 1
        cliente_nit = root.find('cliente_nit').text
        nombre = root.find('nombre').text
        descripcion = root.find('descripcion').text
        configuracion_id = int(root.find('configuracion_id').text)
        fechaInicio = root.find('fechaInicio').text
        fechaFinal_elem = root.find('fechaFinal')
        fechaFinal = fechaFinal_elem.text if fechaFinal_elem is not None else None
        estado = root.find('estado').text
        
        if not validar_fecha(fechaInicio):
            return crear_respuesta_xml('Fecha de inicio invalida. Formato: dd/mm/yyyy', 'ERROR')
        
        if fechaFinal and not validar_fecha(fechaFinal):
            return crear_respuesta_xml('Fecha final invalida. Formato: dd/mm/yyyy', 'ERROR')
        
        nueva_instancia = Instancia(id_instancia, cliente_nit, nombre, descripcion, configuracion_id, fechaInicio, fechaFinal, estado)
        instancias.append(nueva_instancia)
        
        return crear_respuesta_xml(f'Instancia {nombre} creada exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al crear instancia: {str(e)}', 'ERROR')

@app.route('/cargarConfiguraciones', methods=['POST'])
def cargar_configuraciones():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        recursos_elem = root.find('listaRecursos')
        if recursos_elem is not None:
            for recurso in recursos_elem.findall('recurso'):
                id_rec = int(recurso.get('id'))
                nombre = recurso.find('nombre').text
                abreviatura = recurso.find('abreviatura').text
                metrica = recurso.find('metrica').text
                valorXhora = float(recurso.find('valorXhora').text)
                recursos.append(Recurso(id_rec, nombre, abreviatura, metrica, valorXhora))
        
        categorias_elem = root.find('listaCategorias')
        if categorias_elem is not None:
            for categoria in categorias_elem.findall('categoria'):
                cat_id = int(categoria.get('id'))
                nombre = categoria.find('nombre').text
                descripcion = categoria.find('descripcion').text
                cargaTrabajo = categoria.find('cargaTrabajo').text
                categorias.append(Categoria(cat_id, nombre, descripcion, cargaTrabajo))
                
                configs_elem = categoria.find('listaConfiguraciones')
                if configs_elem is not None:
                    for config in configs_elem.findall('configuracion'):
                        config_id = int(config.get('id'))
                        config_nombre = config.find('nombre').text
                        config_descripcion = config.find('descripcion').text
                        
                        nueva_config = Configuracion(config_id, config_nombre, config_descripcion, cat_id)
                        
                        recursos_config = config.find('recursosConfiguracion')
                        if recursos_config is not None:
                            for recurso in recursos_config.findall('recurso'):
                                recurso_id = int(recurso.get('id'))
                                cantidad = int(recurso.text)
                                nueva_config.recursos.append(RecursoConfiguracion(recurso_id, cantidad))
                        
                        configuraciones.append(nueva_config)
        
        clientes_elem = root.find('listaClientes')
        if clientes_elem is not None:
            for cliente in clientes_elem.findall('cliente'):
                nit = cliente.get('nit')
                nombre = cliente.find('nombre').text
                usuario = cliente.find('usuario').text
                clave = cliente.find('clave').text
                correo = cliente.find('correoElectronico').text
                clientes.append(Cliente(nit, nombre, usuario, clave, correo))
                
                instancias_elem = cliente.find('listaInstancias')
                if instancias_elem is not None:
                    for instancia in instancias_elem.findall('instancia'):
                        inst_id = int(instancia.get('id'))
                        inst_nombre = instancia.find('nombre').text
                        descripcion = instancia.find('descripcion').text if instancia.find('descripcion') is not None else ''
                        config_id = int(instancia.find('idConfiguracion').text)
                        fechaInicio = instancia.find('fechaInicio').text
                        fechaFinal_elem = instancia.find('fechaFinal')
                        fechaFinal = fechaFinal_elem.text if fechaFinal_elem is not None else None
                        estado = instancia.find('estado').text
                        instancias.append(Instancia(inst_id, nit, inst_nombre, descripcion, config_id, fechaInicio, fechaFinal, estado))
        
        return crear_respuesta_xml('Configuraciones cargadas exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al cargar configuraciones: {str(e)}', 'ERROR')

@app.route('/cargarConsumos', methods=['POST'])
def cargar_consumos():
    try:
        xml_data = request.data.decode('utf-8')
        root = ET.fromstring(xml_data)
        
        for consumo in root.findall('consumo'):
            nit_cliente = consumo.get('nitCliente')
            instancia_id = int(consumo.get('idInstancia'))
            tiempo = float(consumo.find('tiempo').text)
            fechaHora = consumo.find('fechaHora').text
            
            if not validar_fecha_hora(fechaHora):
                continue
            
            consumos.append(Consumo(instancia_id, fechaHora, tiempo))
        
        return crear_respuesta_xml('Consumos cargados exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al cargar consumos: {str(e)}', 'ERROR')

@app.route('/reset', methods=['POST'])
def reset_database():
    try:
        global recursos, categorias, configuraciones, clientes, instancias, consumos
        recursos = []
        categorias = []
        configuraciones = []
        clientes = []
        instancias = []
        consumos = []
        return crear_respuesta_xml('Sistema reiniciado exitosamente')
    except Exception as e:
        return crear_respuesta_xml(f'Error al reiniciar sistema: {str(e)}', 'ERROR')

@app.route('/generarFactura', methods=['POST'])
def generar_factura():
    return crear_respuesta_xml('Endpoint de generacion de factura. Implementacion en FASE 3')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
