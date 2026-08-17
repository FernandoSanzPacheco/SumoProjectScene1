import xml.etree.ElementTree as ET
import pandas as pd
import os

def procesar_emisiones():
    ruta_rou = os.path.join('data', 'DanielAlcides.rou.xml')
    ruta_tripinfo = os.path.join('data', 'tripinfo_emisiones.xml')

    print("Analizando archivo de rutas para clasificar flota...")
    # 1. Crear diccionario de Clasificación y Combustible basado en el .rou.xml
    tree_rou = ET.parse(ruta_rou)
    vtype_data = {}
    
    for dist in tree_rou.iter('vTypeDistribution'):
        for vtype in dist.iter('vType'):
            vtype_id = vtype.get('id')
            emission_class = vtype.get('emissionClass')
            
            # Extraer prefijo (Ej: AUT, TAX, MIN)
            clase = vtype_id.split('_')[0]
            
            # Determinar combustible inteligentemente
            combustible = "Mixto/Predeterminado"
            
            if emission_class is not None:
                emission_class_lower = emission_class.lower()
                # Se añaden _g y _d para leer correctamente las clasificaciones de HBEFA3
                if "petrol" in emission_class_lower or "_g" in emission_class_lower:
                    combustible = "Gasolina/GLP"
                elif "diesel" in emission_class_lower or "_d" in emission_class_lower:
                    combustible = "Diesel"
                elif "electricity" in emission_class_lower or "bev" in emission_class_lower:
                    combustible = "Eléctrico"
                else:
                    # Para los HBEFA4 UBus que no especifican el combustible en el nombre
                    if clase == "MIN":
                        combustible = "Diesel"
            else:
                # Vehículos a los que SUMO les asigna perfil por defecto (Ej: MOT)
                if clase == "MOT":
                    combustible = "Gasolina"

            vtype_data[vtype_id] = {'Clase': clase, 'Combustible': combustible}

    print("Procesando resultados de la simulación...")
    # 2. Extraer las emisiones del tripinfo
    if not os.path.exists(ruta_tripinfo):
        print(f"Error: No se encuentra el archivo {ruta_tripinfo}. ¡Asegúrate de correr la simulación en SUMO primero!")
        return

    tree_trip = ET.parse(ruta_tripinfo)
    datos = []
    
    for tripinfo in tree_trip.iter('tripinfo'):
        vtype_id = tripinfo.get('vType')
        emissions = tripinfo.find('emissions')
        
        if emissions is not None and vtype_id in vtype_data:
            # SUMO exporta emisiones absolutas en miligramos (mg). Dividimos entre 1000 para Gramos.
            co_g = float(emissions.get('CO_abs', 0)) / 1000.0
            co2_g = float(emissions.get('CO2_abs', 0)) / 1000.0
            hc_g = float(emissions.get('HC_abs', 0)) / 1000.0
            nox_g = float(emissions.get('NOx_abs', 0)) / 1000.0
            pmx_g = float(emissions.get('PMx_abs', 0)) / 1000.0
            fuel_g = float(emissions.get('fuel_abs', 0)) / 1000.0
            
            # Electricidad en kWh
            elec_kwh = float(emissions.get('electricity_abs', 0)) / 1000.0
            
            datos.append({
                'Clase': vtype_data[vtype_id]['Clase'],
                'Combustible': vtype_data[vtype_id]['Combustible'],
                'CO_Gramos': co_g,
                'CO2_Gramos': co2_g,
                'HC_Gramos': hc_g,
                'NOx_Gramos': nox_g,
                'PMx_Gramos': pmx_g,
                'Consumo_Comb_Gramos': fuel_g,
                'Electricidad_kWh': elec_kwh
            })

    # 3. Consolidar en un DataFrame y exportar
    if not datos:
        print("Error: No se encontraron datos de emisiones en el XML. Revisa la configuración de SUMO.")
        return

    df = pd.DataFrame(datos)
    
    # Agrupamos sumando los totales y redondeamos a 2 decimales
    resumen = df.groupby(['Clase', 'Combustible']).sum().round(2).reset_index()
    
    print("\n================ RESULTADOS TOTALES DE EMISIONES (Escenario Base) ================")
    print(resumen.to_string(index=False))
    print("==================================================================================")
    
    # Guardar reporte en CSV
    resumen.to_csv('Reporte_Emisiones_Completo.csv', index=False, sep=';', decimal=',')
    print("\n¡Reporte guardado exitosamente como 'Reporte_Emisiones_Completo.csv'!")

if __name__ == "__main__":
    procesar_emisiones()