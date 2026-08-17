import urllib.request
import re

def obtener_clases_sumo():
    # URL de la documentación oficial web de SUMO (Esta no falla)
    url = "https://sumo.dlr.de/docs/Models/Emissions/HBEFA4-based.html"
    print("Conectando con la documentación oficial de SUMO...")
    
    try:
        # Petición con cabecera de navegador para evitar bloqueos
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        
        # Buscar el texto dentro de las etiquetas de tabla (<td>)
        # En la web, SUMO las lista sin el prefijo, ej: "PC_petrol_Euro-4"
        tds = re.findall(r'<td>(.*?)</td>', html)
        
        clases = []
        for td in tds:
            # Limpiar etiquetas HTML residuales
            c = re.sub(r'<[^>]+>', '', td).strip()
            
            # Filtrar solo los nombres de vehículos
            prefijos = ('PC_', 'LCV_', 'HGV_', 'UBus_', 'Coach_', 'Motorcycle_')
            if c.startswith(prefijos):
                clases.append("HBEFA4/" + c)
                
        # Eliminar duplicados y ordenar
        clases = sorted(list(set(clases)))
        
        nombre_archivo = "Lista_Clases_HBEFA4_Oficial.txt"
        with open(nombre_archivo, "w") as f:
            for c in clases:
                f.write(c + "\n")
                
        print(f"¡Éxito absoluto! Se han extraído {len(clases)} clases oficiales de HBEFA4.")
        print(f"Por favor, abre el archivo '{nombre_archivo}' para ver la lista completa.")
        
    except Exception as e:
        print("Ocurrió un error:", e)

if __name__ == "__main__":
    obtener_clases_sumo()