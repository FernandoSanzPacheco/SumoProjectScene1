import urllib.request
import re

def obtener_clases_hbefa3_fuente():
    # URL directa al repositorio oficial de Eclipse/SUMO
    url = "https://raw.githubusercontent.com/eclipse/sumo/main/src/utils/emissions/HelpersHBEFA3.cpp"
    print("Descargando la base de datos HBEFA3 con la nomenclatura clásica...")
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        texto = urllib.request.urlopen(req).read().decode('utf-8')
        
        # Buscamos cualquier cadena entre comillas en el código C++
        cadenas = re.findall(r'\"([a-zA-Z0-9_]+)\"', texto)
        
        clases = []
        # Agregamos los prefijos clásicos de la versión 3
        prefijos_hbefa3 = ('PC_', 'LDV_', 'HDV_', 'URB_', 'Coach_', 'PTW_')
        
        for c in cadenas:
            # Filtramos para asegurarnos de que capture todo el parque pesado y ligero
            if c.startswith(prefijos_hbefa3) or '_EU' in c:
                clases.append("HBEFA3/" + c)
                
        # Eliminar duplicados y ordenar alfabéticamente
        clases = sorted(list(set(clases)))
        
        nombre_archivo = "Lista_Clases_HBEFA3_Completa.txt"
        with open(nombre_archivo, "w") as f:
            for c in clases:
                f.write(c + "\n")
                
        print(f"¡Éxito absoluto! Se han extraído {len(clases)} clases oficiales de HBEFA3.")
        print(f"Por favor, abre el archivo '{nombre_archivo}' para ver la lista completa.")
        
    except Exception as e:
        print("Ocurrió un error al intentar conectarse:", e)

if __name__ == "__main__":
    obtener_clases_hbefa3_fuente()