import mysql.connector
from tkinter import messagebox

class Conexiones:
    def conexion_bd(self):
        try:
            # Aumentamos el timeout y usamos autocommit
            conexion = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="bd_estacionamiento",
                autocommit=True,      # Guarda cambios sin necesidad de commit manual constante
                connect_timeout=60    # Espera más tiempo antes de rendirse
            )
            
            # Verificación activa (Ping)
            if conexion.is_connected():
                # buffered=True es crucial para evitar errores de "Unread result found"
                cursor = conexion.cursor(buffered=True)
                return conexion, cursor
            else:
                return None, None
                
        except mysql.connector.Error as e:
            print(f"Error Crítico MySQL: {e}")
            # Si el error es de desconexión (2006 o 2013), intentamos reconectar una vez
            if e.errno == 2006 or e.errno == 2013:
                try:
                    print("Reconectando...")
                    conexion.reconnect(attempts=3, delay=2)
                    return conexion, conexion.cursor(buffered=True)
                except:
                    return None, None
            return None, None