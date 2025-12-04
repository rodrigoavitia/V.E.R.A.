import customtkinter as ctk
from tkinter import messagebox
from model.usuarios import Consulta_usuarios


class PasswordDialog(ctk.CTkToplevel):
    def __init__(self, title="Seguridad", text="Ingrese contraseña:"): #CONFIRMACION DE LA CONTRASEÑA SUDOTE PARA ELIMINAR CUALQUIER SUDITO
        super().__init__()
        self.title(title)
        self.geometry("320x180")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        
        self.password = None
        
        # Centrar en pantalla (aprox)
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 320) // 2
        y = (self.winfo_screenheight() - 180) // 2
        self.geometry(f"+{x}+{y}")

        # UI del Dialog
        self.frame = ctk.CTkFrame(self, fg_color="transparent")
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(self.frame, text=text, font=("Arial", 13, "bold")).pack(pady=(0, 10))
        
        # EL CAMBIO CLAVE: show="*"
        self.entry = ctk.CTkEntry(self.frame, show="*", width=200) 
        self.entry.pack(pady=5)
        self.entry.focus()
        self.entry.bind("<Return>", self.on_ok)
        
        btn_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        btn_frame.pack(pady=15)
        
        ctk.CTkButton(btn_frame, text="Cancelar", fg_color="gray", width=80, command=self.destroy).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Confirmar", width=80, command=self.on_ok).pack(side="left", padx=5)
        
        # Esperar a que se cierre
        self.grab_set()
        self.wait_window()

    def on_ok(self, event=None):
        self.password = self.entry.get()
        self.destroy()

    def get_input(self):
        return self.password

# --- VISTA PRINCIPAL ---
class GestionUsuariosView(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.configure(fg_color="#F9FAFB")

        # HEADER
        self.header = ctk.CTkFrame(self, fg_color="white", height=80)
        self.header.pack(fill="x", padx=30, pady=30)
        ctk.CTkLabel(self.header, text="Gestión de Usuarios", font=("Arial", 24, "bold"), text_color="#111827").pack(side="left", padx=20, pady=20)
        ctk.CTkButton(self.header, text="Volver", fg_color="white", text_color="black", border_color="#E5E7EB", border_width=1, command=self.volver).pack(side="right", padx=20)
        ctk.CTkButton(self.header, text="+ Nuevo Usuario", fg_color="#10B981", font=("Arial", 14, "bold"), command=self.ir_registro).pack(side="right", padx=10)
        
        # TABLA
        self.table_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        self.cargar_datos()

    def cargar_datos(self):
        for widget in self.table_frame.winfo_children(): widget.destroy()
        
        headers = ["ID", "Nombre", "Rol", "Estado", "Acciones"]
        for i, h in enumerate(headers):
            w = 150 if h=="Nombre" else 80
            ctk.CTkLabel(self.table_frame, text=h, font=("Arial", 12, "bold"), text_color="gray", width=w, anchor="w").grid(row=0, column=i, padx=10, pady=10, sticky="w")

        datos = Consulta_usuarios.obtener_todos()
        rol_sesion = getattr(self.controller, 'rol_actual', 'Sudito')

        for i, (uid, nom, ape, rol_usuario, estado) in enumerate(datos):
            
            # --- REGLA 1: VISIBILIDAD ---
            if "Sudito" in str(rol_sesion) or "Admin" in str(rol_sesion):
                 if "Sudito" in str(rol_usuario) or "Sudote" in str(rol_usuario) or "Admin" in str(rol_usuario):
                     if "Administrativo" not in str(rol_usuario): # Excepción para personal administrativo
                        continue 

            r = i + 1
            txt_st = "Activo" if estado else "Inactivo"
            col_st = "#10B981" if estado else "#DC2626"
            
            ctk.CTkLabel(self.table_frame, text=str(uid), text_color="black").grid(row=r, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=f"{nom} {ape}", text_color="black").grid(row=r, column=1, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=rol_usuario, text_color="black").grid(row=r, column=2, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=txt_st, text_color=col_st, font=("Arial", 12, "bold")).grid(row=r, column=3, padx=10, pady=5, sticky="w")
            
            btn_txt = "Desactivar" if estado else "Activar"
            btn_col = "#DC2626" if estado else "#10B981"
            
            ctk.CTkButton(self.table_frame, text=btn_txt, fg_color="white", border_color=btn_col, border_width=1, text_color=btn_col, width=80, height=25,
                          command=lambda id=uid, st=estado, r_target=rol_usuario: self.toggle_estado(id, st, r_target)).grid(row=r, column=4, padx=10, pady=5)

    def toggle_estado(self, uid, estado_actual, rol_target):
        nuevo = 0 if estado_actual else 1
        rol_sesion = getattr(self.controller, 'rol_actual', '')

        target_es_admin = "sudito" in str(rol_target).lower() or "admin" in str(rol_target).lower()

        # --- REGLA 2: CONFIRMACIÓN CON PASSWORD OCULTO ---
        if "Sudote" in rol_sesion and target_es_admin and "administrativo" not in str(rol_target).lower():
            
            # Usamos nuestra nueva clase PasswordDialog
            dialog = PasswordDialog(text=f"⚠️ Acción Crítica\nModificar al admin: {rol_target}\nConfirme su contraseña:")
            pwd = dialog.get_input()
            
            if pwd != "admin123": 
                messagebox.showerror("Error", "Contraseña incorrecta. Acción cancelada.")
                return

        if Consulta_usuarios.cambiar_estado(uid, nuevo): 
            self.cargar_datos()

    def ir_registro(self):
        self.controller.show_frame("RegistrarUsuario")

    def volver(self):
        self.controller.show_frame(self.controller.vista_retorno)