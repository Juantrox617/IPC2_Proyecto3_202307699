from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
import io
import re

API_URL = 'http://127.0.0.1:5000'

def extraer_fecha(texto):
    if not texto:
        return texto
    patron = r'\d{2}/\d{2}/\d{4}'
    match = re.search(patron, texto)
    if match:
        return match.group(0)
    return texto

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
            fecha_inicio_raw = instancia.find('fechaInicio').text
            instancias.append({
                'id': instancia.find('id').text,
                'cliente_nit': instancia.find('cliente_nit').text,
                'nombre': instancia.find('nombre').text,
                'descripcion': instancia.find('descripcion').text,
                'configuracion_id': instancia.find('configuracion_id').text,
                'fechaInicio': extraer_fecha(fecha_inicio_raw),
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
            
            recursos_dict = {}
            for recurso in root.find('recursos').findall('recurso'):
                recursos_dict[int(recurso.find('id').text)] = {
                    'nombre': recurso.find('nombre').text,
                    'metrica': recurso.find('metrica').text,
                    'valorXhora': float(recurso.find('valorXhora').text)
                }
            
            configuraciones_dict = {}
            for cfg in root.find('configuraciones').findall('configuracion'):
                config_id = int(cfg.find('id').text)
                configuraciones_dict[config_id] = {
                    'nombre': cfg.find('nombre').text,
                    'recursos': []
                }
                
                recursos_elem = cfg.find('recursos')
                if recursos_elem is not None:
                    for rec in recursos_elem.findall('recurso'):
                        rec_id = int(rec.find('id').text)
                        cantidad = int(rec.find('cantidad').text)
                        if rec_id in recursos_dict:
                            configuraciones_dict[config_id]['recursos'].append({
                                'id': rec_id,
                                'nombre': recursos_dict[rec_id]['nombre'],
                                'cantidad': cantidad,
                                'metrica': recursos_dict[rec_id]['metrica'],
                                'valorXhora': recursos_dict[rec_id]['valorXhora']
                            })
            
            instancias_cliente = []
            total_general = 0.0
            
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d/%m/%Y')
            fecha_fin_obj = datetime.strptime(fecha_fin, '%d/%m/%Y')
            
            consumos_elem = root.find('consumos')
            if consumos_elem is None:
                messages.warning(request, 'No se encontraron consumos registrados')
                return redirect('generar_factura')
            
            instancias_consumo = {}
            
            for consumo in consumos_elem.findall('consumo'):
                fecha_hora_text = consumo.find('fechaHora').text
                try:
                    fecha_consumo = datetime.strptime(fecha_hora_text, '%d/%m/%Y %H:%M')
                except:
                    continue
                
                if fecha_inicio_obj <= fecha_consumo <= fecha_fin_obj:
                    inst_id = int(consumo.find('idInstancia').text)
                    tiempo = float(consumo.find('tiempo').text)
                    
                    instancia = None
                    for inst in root.find('instancias').findall('instancia'):
                        if int(inst.find('id').text) == inst_id:
                            instancia = inst
                            break
                    
                    if instancia is not None and instancia.find('cliente_nit').text == nit_cliente:
                        estado_inst = instancia.find('estado').text
                        if estado_inst in ['activa', 'VIGENTE']:
                            config_id = int(instancia.find('configuracion_id').text)
                            
                            if config_id in configuraciones_dict:
                                if inst_id not in instancias_consumo:
                                    instancias_consumo[inst_id] = {
                                        'id': inst_id,
                                        'nombre': instancia.find('nombre').text,
                                        'estado': estado_inst,
                                        'config_id': config_id,
                                        'tiempo_total': 0.0,
                                        'consumos_detalle': []
                                    }
                                
                                instancias_consumo[inst_id]['tiempo_total'] += tiempo
                                instancias_consumo[inst_id]['consumos_detalle'].append({
                                    'fechaHora': fecha_hora_text,
                                    'tiempo': tiempo
                                })
            
            for inst_id, inst_data in instancias_consumo.items():
                config_id = inst_data['config_id']
                tiempo_total = inst_data['tiempo_total']
                
                recursos_factura = []
                subtotal_instancia = 0.0
                
                for recurso_config in configuraciones_dict[config_id]['recursos']:
                    subtotal_recurso = recurso_config['cantidad'] * recurso_config['valorXhora'] * tiempo_total
                    subtotal_instancia += subtotal_recurso
                    
                    recursos_factura.append({
                        'nombre': recurso_config['nombre'],
                        'cantidad': recurso_config['cantidad'],
                        'metrica': recurso_config['metrica'],
                        'valorXhora': recurso_config['valorXhora'],
                        'tiempo': tiempo_total,
                        'subtotal': round(subtotal_recurso, 2)
                    })
                
                total_general += subtotal_instancia
                
                instancias_cliente.append({
                    'id': inst_data['id'],
                    'nombre': inst_data['nombre'],
                    'estado': inst_data['estado'],
                    'tiempo_total': round(tiempo_total, 2),
                    'consumos_detalle': inst_data['consumos_detalle'],
                    'recursos': recursos_factura,
                    'subtotal': round(subtotal_instancia, 2)
                })
            
            if not instancias_cliente:
                messages.warning(request, f'No se encontraron consumos para el cliente {cliente["nombre"]} en el rango de fechas especificado.')
            
            context = {
                'cliente': cliente,
                'instancias': instancias_cliente,
                'fecha_inicio': fecha_inicio,
                'fecha_fin': fecha_fin,
                'total': round(total_general, 2)
            }
            
            return render(request, 'factura_resultado.html', context)
            
        except Exception as e:
            messages.error(request, f'Error al generar factura: {str(e)}')
            return redirect('generar_factura')
    
    return render(request, 'generar_factura.html')

def generar_factura_pdf(request):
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
            
            recursos_dict = {}
            for recurso in root.find('recursos').findall('recurso'):
                recursos_dict[int(recurso.find('id').text)] = {
                    'nombre': recurso.find('nombre').text,
                    'metrica': recurso.find('metrica').text,
                    'valorXhora': float(recurso.find('valorXhora').text)
                }
            
            configuraciones_dict = {}
            for cfg in root.find('configuraciones').findall('configuracion'):
                config_id = int(cfg.find('id').text)
                configuraciones_dict[config_id] = {
                    'nombre': cfg.find('nombre').text,
                    'recursos': []
                }
                
                recursos_elem = cfg.find('recursos')
                if recursos_elem is not None:
                    for rec in recursos_elem.findall('recurso'):
                        rec_id = int(rec.find('id').text)
                        cantidad = int(rec.find('cantidad').text)
                        if rec_id in recursos_dict:
                            configuraciones_dict[config_id]['recursos'].append({
                                'id': rec_id,
                                'nombre': recursos_dict[rec_id]['nombre'],
                                'cantidad': cantidad,
                                'metrica': recursos_dict[rec_id]['metrica'],
                                'valorXhora': recursos_dict[rec_id]['valorXhora']
                            })
            
            instancias_cliente = []
            total_general = 0.0
            
            fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d/%m/%Y')
            fecha_fin_obj = datetime.strptime(fecha_fin, '%d/%m/%Y')
            
            consumos_elem = root.find('consumos')
            if consumos_elem is None:
                messages.warning(request, 'No se encontraron consumos registrados')
                return redirect('generar_factura')
            
            instancias_consumo = {}
            
            for consumo in consumos_elem.findall('consumo'):
                fecha_hora_text = consumo.find('fechaHora').text
                try:
                    fecha_consumo = datetime.strptime(fecha_hora_text, '%d/%m/%Y %H:%M')
                except:
                    continue
                
                if fecha_inicio_obj <= fecha_consumo <= fecha_fin_obj:
                    inst_id = int(consumo.find('idInstancia').text)
                    tiempo = float(consumo.find('tiempo').text)
                    
                    instancia = None
                    for inst in root.find('instancias').findall('instancia'):
                        if int(inst.find('id').text) == inst_id:
                            instancia = inst
                            break
                    
                    if instancia is not None and instancia.find('cliente_nit').text == nit_cliente:
                        estado_inst = instancia.find('estado').text
                        if estado_inst in ['activa', 'VIGENTE']:
                            config_id = int(instancia.find('configuracion_id').text)
                            
                            if config_id in configuraciones_dict:
                                if inst_id not in instancias_consumo:
                                    instancias_consumo[inst_id] = {
                                        'id': inst_id,
                                        'nombre': instancia.find('nombre').text,
                                        'estado': estado_inst,
                                        'config_id': config_id,
                                        'tiempo_total': 0.0,
                                        'consumos_detalle': []
                                    }
                                
                                instancias_consumo[inst_id]['tiempo_total'] += tiempo
                                instancias_consumo[inst_id]['consumos_detalle'].append({
                                    'fechaHora': fecha_hora_text,
                                    'tiempo': tiempo
                                })
            
            for inst_id, inst_data in instancias_consumo.items():
                config_id = inst_data['config_id']
                tiempo_total = inst_data['tiempo_total']
                
                recursos_factura = []
                subtotal_instancia = 0.0
                
                for recurso_config in configuraciones_dict[config_id]['recursos']:
                    subtotal_recurso = recurso_config['cantidad'] * recurso_config['valorXhora'] * tiempo_total
                    subtotal_instancia += subtotal_recurso
                    
                    recursos_factura.append({
                        'nombre': recurso_config['nombre'],
                        'cantidad': recurso_config['cantidad'],
                        'metrica': recurso_config['metrica'],
                        'valorXhora': recurso_config['valorXhora'],
                        'tiempo': tiempo_total,
                        'subtotal': round(subtotal_recurso, 2)
                    })
                
                total_general += subtotal_instancia
                
                instancias_cliente.append({
                    'id': inst_data['id'],
                    'nombre': inst_data['nombre'],
                    'estado': inst_data['estado'],
                    'tiempo_total': round(tiempo_total, 2),
                    'consumos_detalle': inst_data['consumos_detalle'],
                    'recursos': recursos_factura,
                    'subtotal': round(subtotal_instancia, 2)
                })
            
            if not instancias_cliente:
                messages.warning(request, 'No se encontraron consumos para generar el PDF en el rango de fechas especificado')
                return redirect('generar_factura')
            
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#667eea'),
                alignment=TA_CENTER,
                spaceAfter=12
            )
            
            subtitle_style = ParagraphStyle(
                'CustomSubtitle',
                parent=styles['Normal'],
                fontSize=16,
                textColor=colors.HexColor('#764ba2'),
                alignment=TA_CENTER,
                spaceAfter=20
            )
            
            elements.append(Paragraph('TECNOLOGÍAS CHAPINAS S.A.', title_style))
            elements.append(Paragraph('FACTURA', subtitle_style))
            elements.append(Spacer(1, 0.3*inch))
            
            info_data = [
                ['Cliente:', cliente['nombre'], 'NIT:', cliente['nit']],
                ['Fecha Inicio:', fecha_inicio, 'Fecha Fin:', fecha_fin]
            ]
            
            info_table = Table(info_data, colWidths=[1.5*inch, 2.5*inch, 1.5*inch, 1.5*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e7f3ff')),
                ('BACKGROUND', (2, 0), (2, -1), colors.HexColor('#e7f3ff')),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#667eea')),
                ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#667eea')),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(info_table)
            elements.append(Spacer(1, 0.4*inch))
            
            for instancia in instancias_cliente:
                inst_title = Paragraph(f"<b>Instancia: {instancia['nombre']}</b>", styles['Heading3'])
                elements.append(inst_title)
                elements.append(Spacer(1, 0.1*inch))
                
                recursos_data = [['Recurso', 'Cantidad', 'Valor/Hora', 'Subtotal']]
                
                for recurso in instancia['recursos']:
                    recursos_data.append([
                        recurso['nombre'],
                        f"{recurso['cantidad']} {recurso['metrica']}",
                        f"Q {recurso['valorXhora']:.2f}",
                        f"Q {recurso['subtotal']:.2f}"
                    ])
                
                recursos_data.append(['', '', 'Subtotal Instancia:', f"Q {instancia['subtotal']:.2f}"])
                
                recursos_table = Table(recursos_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                recursos_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
                    ('GRID', (0, 0), (-1, -2), 1, colors.grey),
                    ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e7f3ff')),
                    ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ]))
                
                elements.append(recursos_table)
                elements.append(Spacer(1, 0.3*inch))
            
            total_data = [['TOTAL A PAGAR:', f"Q {round(total_general, 2):.2f}"]]
            total_table = Table(total_data, colWidths=[5*inch, 2*inch])
            total_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#667eea')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 14),
                ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ]))
            
            elements.append(total_table)
            
            doc.build(elements)
            
            buffer.seek(0)
            response = HttpResponse(buffer.read(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="factura_{nit_cliente}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
            
            return response
            
        except Exception as e:
            messages.error(request, f'Error al generar PDF: {str(e)}')
            return redirect('generar_factura')
    
    return redirect('generar_factura')

def ayuda(request):
    return render(request, 'ayuda.html')

def reportes_pdf(request):
    return render(request, 'reportes_pdf.html')

def analisis_ventas(request):
    if request.method == 'POST':
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin')
        tipo_analisis = request.POST.get('tipo_analisis')
        
        if not fecha_inicio or not fecha_fin or not tipo_analisis:
            messages.error(request, 'Todos los campos son obligatorios')
            return render(request, 'analisis_ventas.html')
        
        try:
            datetime.strptime(fecha_inicio, '%d/%m/%Y')
            datetime.strptime(fecha_fin, '%d/%m/%Y')
        except ValueError:
            messages.error(request, 'Formato de fecha inválido. Use dd/mm/aaaa')
            return render(request, 'analisis_ventas.html')
        
        if fecha_inicio > fecha_fin:
            messages.error(request, 'La fecha de inicio debe ser menor o igual a la fecha fin')
            return render(request, 'analisis_ventas.html')
        
        try:
            response = requests.get(f'{API_URL}/consultarDatos')
            
            if response.status_code != 200:
                messages.error(request, 'Error al consultar datos del servidor')
                return render(request, 'analisis_ventas.html')
            
            root = ET.fromstring(response.content)
            
            recursos_dict = {}
            for recurso in root.find('recursos').findall('recurso'):
                rec_id = int(recurso.find('id').text)
                recursos_dict[rec_id] = {
                    'nombre': recurso.find('nombre').text,
                    'metrica': recurso.find('metrica').text,
                    'valorXhora': float(recurso.find('valorXhora').text)
                }
            
            categorias_dict = {}
            for categoria in root.find('categorias').findall('categoria'):
                cat_id = int(categoria.find('id').text)
                categorias_dict[cat_id] = categoria.find('nombre').text
            
            configuraciones_dict = {}
            for config in root.find('configuraciones').findall('configuracion'):
                config_id = int(config.find('id').text)
                cat_id = int(config.find('categoria_id').text)
                
                recursos = []
                recursos_elem = config.find('recursos')
                if recursos_elem is not None:
                    for rec in recursos_elem.findall('recurso'):
                        rec_id = int(rec.find('id').text)
                        cantidad = float(rec.find('cantidad').text)
                        
                        if rec_id in recursos_dict:
                            recursos.append({
                                'id': rec_id,
                                'nombre': recursos_dict[rec_id]['nombre'],
                                'cantidad': cantidad,
                                'metrica': recursos_dict[rec_id]['metrica'],
                                'valorXhora': recursos_dict[rec_id]['valorXhora']
                            })
                
                configuraciones_dict[config_id] = {
                    'nombre': config.find('nombre').text,
                    'categoria_id': cat_id,
                    'categoria_nombre': categorias_dict.get(cat_id, 'Sin categoría'),
                    'recursos': recursos
                }
            
            if tipo_analisis == 'categorias':
                return generar_pdf_categorias(request, root, configuraciones_dict, fecha_inicio, fecha_fin)
            else:
                return generar_pdf_recursos(request, root, recursos_dict, configuraciones_dict, fecha_inicio, fecha_fin)
                
        except Exception as e:
            messages.error(request, f'Error al generar análisis: {str(e)}')
            return render(request, 'analisis_ventas.html')
    
    return render(request, 'analisis_ventas.html')

def generar_pdf_categorias(request, root, configuraciones_dict, fecha_inicio, fecha_fin):
    categorias_ingresos = {}
    configuraciones_ingresos = {}
    
    fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d/%m/%Y')
    fecha_fin_obj = datetime.strptime(fecha_fin, '%d/%m/%Y')
    
    consumos = root.find('consumos')
    if consumos is None:
        messages.warning(request, 'No se encontraron consumos registrados')
        return render(request, 'analisis_ventas.html')
    
    for consumo in consumos.findall('consumo'):
        fecha_hora_text = consumo.find('fechaHora').text
        try:
            fecha_consumo = datetime.strptime(fecha_hora_text, '%d/%m/%Y %H:%M')
        except:
            continue
        
        if fecha_inicio_obj <= fecha_consumo <= fecha_fin_obj:
            inst_id = int(consumo.find('idInstancia').text)
            tiempo = float(consumo.find('tiempo').text)
            
            instancia = None
            for inst in root.find('instancias').findall('instancia'):
                if int(inst.find('id').text) == inst_id:
                    instancia = inst
                    break
            
            if instancia is not None:
                estado_inst = instancia.find('estado').text
                if estado_inst in ['activa', 'VIGENTE']:
                    config_id = int(instancia.find('configuracion_id').text)
                    
                    if config_id in configuraciones_dict:
                        config_info = configuraciones_dict[config_id]
                        cat_nombre = config_info['categoria_nombre']
                        config_nombre = config_info['nombre']
                        
                        subtotal = 0.0
                        for recurso in config_info['recursos']:
                            subtotal += recurso['cantidad'] * recurso['valorXhora'] * tiempo
                        
                        if cat_nombre not in categorias_ingresos:
                            categorias_ingresos[cat_nombre] = 0.0
                        categorias_ingresos[cat_nombre] += subtotal
                        
                        key = f"{cat_nombre} - {config_nombre}"
                        if key not in configuraciones_ingresos:
                            configuraciones_ingresos[key] = 0.0
                        configuraciones_ingresos[key] += subtotal
    
    if not categorias_ingresos:
        messages.warning(request, 'No se encontraron datos para generar el análisis en el rango especificado')
        return render(request, 'analisis_ventas.html')
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    elements.append(Paragraph('Análisis de Ventas por Categorías', title_style))
    elements.append(Paragraph(f'Período: {fecha_inicio} al {fecha_fin}', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    elements.append(Paragraph('Top Categorías por Ingresos', styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    categorias_sorted = sorted(categorias_ingresos.items(), key=lambda x: x[1], reverse=True)
    
    cat_data = [['Categoría', 'Ingresos Totales (Q)']]
    for cat, ingreso in categorias_sorted:
        cat_data.append([cat, f'Q {ingreso:,.2f}'])
    
    cat_table = Table(cat_data, colWidths=[4*inch, 2*inch])
    cat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(cat_table)
    elements.append(Spacer(1, 0.4*inch))
    
    elements.append(Paragraph('Top Configuraciones por Ingresos', styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    config_sorted = sorted(configuraciones_ingresos.items(), key=lambda x: x[1], reverse=True)
    
    config_data = [['Categoría - Configuración', 'Ingresos Totales (Q)']]
    for config, ingreso in config_sorted[:10]:
        config_data.append([config, f'Q {ingreso:,.2f}'])
    
    config_table = Table(config_data, colWidths=[4*inch, 2*inch])
    config_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(config_table)
    
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="analisis_categorias_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    return response

def generar_pdf_recursos(request, root, recursos_dict, configuraciones_dict, fecha_inicio, fecha_fin):
    recursos_ingresos = {}
    
    fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d/%m/%Y')
    fecha_fin_obj = datetime.strptime(fecha_fin, '%d/%m/%Y')
    
    consumos = root.find('consumos')
    if consumos is None:
        messages.warning(request, 'No se encontraron consumos registrados')
        return render(request, 'analisis_ventas.html')
    
    for consumo in consumos.findall('consumo'):
        fecha_hora_text = consumo.find('fechaHora').text
        try:
            fecha_consumo = datetime.strptime(fecha_hora_text, '%d/%m/%Y %H:%M')
        except:
            continue
        
        if fecha_inicio_obj <= fecha_consumo <= fecha_fin_obj:
            inst_id = int(consumo.find('idInstancia').text)
            tiempo = float(consumo.find('tiempo').text)
            
            instancia = None
            for inst in root.find('instancias').findall('instancia'):
                if int(inst.find('id').text) == inst_id:
                    instancia = inst
                    break
            
            if instancia is not None:
                estado_inst = instancia.find('estado').text
                if estado_inst in ['activa', 'VIGENTE']:
                    config_id = int(instancia.find('configuracion_id').text)
                    
                    if config_id in configuraciones_dict:
                        for recurso in configuraciones_dict[config_id]['recursos']:
                            rec_nombre = recurso['nombre']
                            ingreso = recurso['cantidad'] * recurso['valorXhora'] * tiempo
                            cantidad_consumida = recurso['cantidad'] * tiempo
                            
                            if rec_nombre not in recursos_ingresos:
                                recursos_ingresos[rec_nombre] = {
                                    'ingreso': 0.0,
                                    'metrica': recurso['metrica'],
                                    'cantidad_total': 0.0
                                }
                            
                            recursos_ingresos[rec_nombre]['ingreso'] += ingreso
                            recursos_ingresos[rec_nombre]['cantidad_total'] += cantidad_consumida
    
    if not recursos_ingresos:
        messages.warning(request, 'No se encontraron datos para generar el análisis en el rango especificado')
        return render(request, 'analisis_ventas.html')
        return render(request, 'analisis_ventas.html')
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    elements.append(Paragraph('Análisis de Ventas por Recursos', title_style))
    elements.append(Paragraph(f'Período: {fecha_inicio} al {fecha_fin}', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    elements.append(Paragraph('Top Recursos por Ingresos Generados', styles['Heading2']))
    elements.append(Spacer(1, 0.2*inch))
    
    recursos_sorted = sorted(recursos_ingresos.items(), key=lambda x: x[1]['ingreso'], reverse=True)
    
    rec_data = [['Recurso', 'Cantidad Total', 'Métrica', 'Ingresos Totales (Q)']]
    for rec_nombre, rec_info in recursos_sorted:
        rec_data.append([
            rec_nombre,
            f"{rec_info['cantidad_total']:.2f}",
            rec_info['metrica'],
            f'Q {rec_info["ingreso"]:,.2f}'
        ])
    
    rec_table = Table(rec_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1.5*inch])
    rec_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(rec_table)
    
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="analisis_recursos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    return response


