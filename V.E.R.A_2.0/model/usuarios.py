from conexionBD import Conexiones
from tkinter import messagebox

class Consulta_usuarios:
    @staticmethod
    @staticmethod
    def login(email, password):
        """Busca usuario con rol de Admin en la tabla USUARIOS"""
        try:
            mi_conexion = Conexiones()
            conexion, cursor = mi_conexion.conexion_bd()
            
            if conexion and cursor:
                sql = "SELECT nombre, rol FROM usuarios WHERE email = %s AND password = %s AND estado = 1"
                cursor.execute(sql, (email, password))
                
                resultado = cursor.fetchone()
                cursor.close()
                conexion.close()
                return resultado
        except Exception as e:
            print(f"Error en login: {e}")
            return None

    @staticmethod
    def registrar_persona(nombre, ape_pat, ape_mat, rol, estado, email=None, password=None):
        try:
            mi_conexion = Conexiones()
            conexion, cursor = mi_conexion.conexion_bd()
            if conexion and cursor:
                estado_int = 1 if estado else 0
                sql = "INSERT INTO usuarios (nombre, apellido_paterno, apellido_materno, rol, email, password, estado) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                valores = (nombre, ape_pat, ape_mat, rol, email, password, estado_int)
                cursor.execute(sql, valores)
                ultimo_id = cursor.lastrowid
                conexion.commit()
                cursor.close(); conexion.close()
                return ultimo_id
        except Exception as e:
            messagebox.showerror("Error BD", f"{e}")
            return None

    # --- NUEVO: OBTENER TODOS ---
    @staticmethod
    def obtener_todos():
        try:
            mi_conexion = Conexiones()
            conexion, cursor = mi_conexion.conexion_bd()
            if conexion and cursor:
                sql = "SELECT id, nombre, apellido_paterno, rol, estado FROM usuarios ORDER BY id DESC"
                cursor.execute(sql)
                res = cursor.fetchall()
                cursor.close(); conexion.close()
                return res
        except: return []

    # --- NUEVO: CAMBIAR ESTADO ---
    @staticmethod
    def cambiar_estado(id_usr, nuevo_estado):
        try:
            mi_conexion = Conexiones()
            conexion, cursor = mi_conexion.conexion_bd()
            if conexion and cursor:
                cursor.execute("UPDATE usuarios SET estado = %s WHERE id = %s", (nuevo_estado, id_usr))
                conexion.commit()
                cursor.close(); conexion.close()
                return True
        except: return False