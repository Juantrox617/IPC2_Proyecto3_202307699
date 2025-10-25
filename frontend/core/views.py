from django.shortcuts import render, redirect
from django.contrib import messages
import requests
import xml.etree.ElementTree as ET

API_URL = 'http://127.0.0.1:5000'

def index(request):
    return render(request, 'index.html')

def cargar_configuracion(request):
    if request.method == 'POST' and request.FILES.get('archivo'):
        try:
            archivo = request.FILES['archivo']
            contenido = archivo.read().decode('utf-8')
            
            response = requests.post(f'{API_URL}/cargarConfiguraciones', 
                                   data=contenido.encode('utf-8'),
                                   headers={'Content-Type': 'application/xml'})
            
            root = ET.fromstring(response.content)
            estado = root.find('estado').text
            mensaje = root.find('mensaje').text
            
            if estado == 'OK':
                messages.success(request, mensaje)
            else:
                messages.error(request, mensaje)
                
        except Exception as e:
            messages.error(request, f'Error al cargar archivo: {str(e)}')
        
        return redirect('index')
    
    return render(request, 'cargar_configuracion.html')

def cargar_consumo(request):
    if request.method == 'POST' and request.FILES.get('archivo'):
        try:
            archivo = request.FILES['archivo']
            contenido = archivo.read().decode('utf-8')
            
            response = requests.post(f'{API_URL}/cargarConsumos', 
                                   data=contenido.encode('utf-8'),
                                   headers={'Content-Type': 'application/xml'})
            
            root = ET.fromstring(response.content)
            estado = root.find('estado').text
            mensaje = root.find('mensaje').text
            
            if estado == 'OK':
                messages.success(request, mensaje)
            else:
                messages.error(request, mensaje)
                
        except Exception as e:
            messages.error(request, f'Error al cargar archivo: {str(e)}')
        
        return redirect('index')
    
    return render(request, 'cargar_consumo.html')

def consultar_datos(request):
    try:
        response = requests.get(f'{API_URL}/consultarDatos')
        root = ET.fromstring(response.content)
        
        recursos = []
        for recurso in root.find('recursos').findall('recurso'):
            recursos.append({
                'id': recurso.find('id').text,
                'nombre': recurso.find('nombre').text,
                'abreviatura': recurso.find('abreviatura').text,
                'metrica': recurso.find('metrica').text,
                'valorXhora': recurso.find('valorXhora').text
            })
        
        categorias = []
        for categoria in root.find('categorias').findall('categoria'):
            categorias.append({
                'id': categoria.find('id').text,
                'nombre': categoria.find('nombre').text,
                'descripcion': categoria.find('descripcion').text,
                'cargaTrabajo': categoria.find('cargaTrabajo').text
            })
        
        configuraciones = []
        for config in root.find('configuraciones').findall('configuracion'):
            recursos_config = []
            recursos_elem = config.find('recursos')
            if recursos_elem is not None:
                for rec in recursos_elem.findall('recurso'):
                    recursos_config.append({
                        'nombre': rec.find('nombre').text,
                        'cantidad': rec.find('cantidad').text
                    })
            
            configuraciones.append({
                'id': config.find('id').text,
                'nombre': config.find('nombre').text,
                'descripcion': config.find('descripcion').text,
                'categoria_id': config.find('categoria_id').text,
                'recursos': recursos_config
            })
        
        clientes = []
        for cliente in root.find('clientes').findall('cliente'):
            clientes.append({
                'nit': cliente.find('nit').text,
                'nombre': cliente.find('nombre').text,
                'usuario': cliente.find('usuario').text,
                'correo': cliente.find('correo').text
            })
        
        instancias = []
        for instancia in root.find('instancias').findall('instancia'):
            fecha_final = instancia.find('fechaFinal')
            instancias.append({
                'id': instancia.find('id').text,
                'cliente_nit': instancia.find('cliente_nit').text,
                'nombre': instancia.find('nombre').text,
                'descripcion': instancia.find('descripcion').text,
                'configuracion_id': instancia.find('configuracion_id').text,
                'fechaInicio': instancia.find('fechaInicio').text,
                'fechaFinal': fecha_final.text if fecha_final is not None else 'N/A',
                'estado': instancia.find('estado').text
            })
        
        context = {
            'recursos': recursos,
            'categorias': categorias,
            'configuraciones': configuraciones,
            'clientes': clientes,
            'instancias': instancias
        }
        
        return render(request, 'consultar_datos.html', context)
        
    except Exception as e:
        messages.error(request, f'Error al consultar datos: {str(e)}')
        return redirect('index')

def reset_database(request):
    if request.method == 'POST':
        try:
            response = requests.post(f'{API_URL}/reset')
            root = ET.fromstring(response.content)
            estado = root.find('estado').text
            mensaje = root.find('mensaje').text
            
            if estado == 'OK':
                messages.success(request, mensaje)
            else:
                messages.error(request, mensaje)
                
        except Exception as e:
            messages.error(request, f'Error al reiniciar sistema: {str(e)}')
        
        return redirect('index')
    
    return render(request, 'reset_database.html')

def crear_datos(request):
    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        
        try:
            if tipo == 'recurso':
                xml_data = f'''<recurso>
                    <nombre>{request.POST.get('nombre')}</nombre>
                    <abreviatura>{request.POST.get('abreviatura')}</abreviatura>
                    <metrica>{request.POST.get('metrica')}</metrica>
                    <valorXhora>{request.POST.get('valorXhora')}</valorXhora>
                </recurso>'''
                response = requests.post(f'{API_URL}/crearRecurso', data=xml_data.encode('utf-8'), headers={'Content-Type': 'application/xml'})
                
            elif tipo == 'categoria':
                xml_data = f'''<categoria>
                    <nombre>{request.POST.get('nombre')}</nombre>
                    <descripcion>{request.POST.get('descripcion')}</descripcion>
                    <cargaTrabajo>{request.POST.get('cargaTrabajo')}</cargaTrabajo>
                </categoria>'''
                response = requests.post(f'{API_URL}/crearCategoria', data=xml_data.encode('utf-8'), headers={'Content-Type': 'application/xml'})
                
            elif tipo == 'cliente':
                xml_data = f'''<cliente>
                    <nit>{request.POST.get('nit')}</nit>
                    <nombre>{request.POST.get('nombre')}</nombre>
                    <usuario>{request.POST.get('usuario')}</usuario>
                    <clave>{request.POST.get('clave')}</clave>
                    <correo>{request.POST.get('correo')}</correo>
                </cliente>'''
                response = requests.post(f'{API_URL}/crearCliente', data=xml_data.encode('utf-8'), headers={'Content-Type': 'application/xml'})
            
            root = ET.fromstring(response.content)
            estado = root.find('estado').text
            mensaje = root.find('mensaje').text
            
            if estado == 'OK':
                messages.success(request, mensaje)
            else:
                messages.error(request, mensaje)
                
        except Exception as e:
            messages.error(request, f'Error al crear dato: {str(e)}')
        
        return redirect('crear_datos')
    
    return render(request, 'crear_datos.html')

def generar_factura(request):
    if request.method == 'POST':
        nit_cliente = request.POST.get('nit_cliente')
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin')
        
        try:
            response = requests.get(f'{API_URL}/consultarDatos')
            root = ET.fromstring(response.content)
            
            cliente = None
            for cli in root.find('clientes').findall('cliente'):
                if cli.find('nit').text == nit_cliente:
                    cliente = {
                        'nit': cli.find('nit').text,
                        'nombre': cli.find('nombre').text,
                        'correo': cli.find('correo').text
                    }
                    break
            
            if not cliente:
                messages.error(request, 'Cliente no encontrado')
                return redirect('generar_factura')
            
            instancias_cliente = []
            for inst in root.find('instancias').findall('instancia'):
                if inst.find('cliente_nit').text == nit_cliente:
                    config_id = int(inst.find('configuracion_id').text)
                    
                    config = None
                    for cfg in root.find('configuraciones').findall('configuracion'):
                        if int(cfg.find('id').text) == config_id:
                            config = {
                                'nombre': cfg.find('nombre').text,
                                'recursos': []
                            }
                            
                            for rec in cfg.find('recursos').findall('recurso'):
                                rec_id = int(rec.find('id').text)
                                cantidad = int(rec.find('cantidad').text)
                                
                                for recurso in root.find('recursos').findall('recurso'):
                                    if int(recurso.find('id').text) == rec_id:
                                        config['recursos'].append({
                                            'nombre': recurso.find('nombre').text,
                                            'cantidad': cantidad,
                                            'valorXhora': float(recurso.find('valorXhora').text)
                                        })
                                        break
                            break
                    
                    instancias_cliente.append({
                        'id': int(inst.find('id').text),
                        'nombre': inst.find('nombre').text,
                        'configuracion': config
                    })
            
            factura_data = {
                'cliente': cliente,
                'instancias': instancias_cliente,
                'fecha_inicio': fecha_inicio,
                'fecha_fin': fecha_fin
            }
            
            return render(request, 'factura_resultado.html', factura_data)
            
        except Exception as e:
            messages.error(request, f'Error al generar factura: {str(e)}')
            return redirect('generar_factura')
    
    return render(request, 'generar_factura.html')

def ayuda(request):
    return render(request, 'ayuda.html')
