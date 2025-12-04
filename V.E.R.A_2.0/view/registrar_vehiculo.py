import customtkinter as ctk
from tkinter import filedialog, messagebox
from model.vehiculos import Consultas_vehiculos

class RegistrarVehiculo(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.configure(fg_color="#F9FAFB")
        self.usuario_id_seleccionado = None

        self.datos_vehiculos = {
            "Toyota": ["Corolla", "Yaris", "Hilux"], "Ford": ["Fiesta", "Focus", "Ranger"], "Otro": ["Otro"],
            "Chevrolet": ["Spark", "Aveo", "Cruze"], "Nissan": ["Versa", "Sentra", "March"], "Otro": ["Otro"],
            "Volkswagen": ["Jetta", "Vento", "Polo"], "Honda": ["Civic", "City", "CR-V"], "Otro": ["Otro"],
            "Kia": ["Rio", "Forte", "Seltos"], "Hyundai": ["Grand i10", "Elantra"], "Otro": ["Otro"]
        }
        self.lista_marcas = list(self.datos_vehiculos.keys())

        # UI
        self.main_card = ctk.CTkFrame(self, fg_color="white", corner_radius=10, border_color="#E5E7EB", border_width=1)
        self.main_card.pack(fill="both", expand=True, padx=40, pady=40)

        self.header = ctk.CTkFrame(self.main_card, fg_color="transparent", height=70); self.header.pack(fill="x")
        ctk.CTkLabel(self.header, text="Registro de Vehículo", font=("Arial", 20, "bold"), text_color="#101828").pack(side="left", padx=30, pady=20)
        ctk.CTkButton(self.header, text="Volver", fg_color="white", text_color="black", border_color="#E5E7EB", border_width=1, command=self.volver_menu).pack(side="right", padx=30)
        ctk.CTkFrame(self.header, height=2, fg_color="#F3F4F6").pack(side="bottom", fill="x")

        # Body
        self.body = ctk.CTkFrame(self.main_card, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=30, pady=20)
        self.body.columnconfigure(0, weight=1); self.body.columnconfigure(1, weight=1)

        # IZQUIERDA
        self.col_left = ctk.CTkFrame(self.body, fg_color="transparent"); self.col_left.grid(row=0, column=0, sticky="nsew", padx=20)
        ctk.CTkLabel(self.col_left, text="Propietario (Buscar por Nombre)", font=("Arial", 14, "bold"), text_color="#101828").pack(fill="x")
        
        self.entry_busqueda = ctk.CTkEntry(self.col_left, placeholder_text="Ej. Juan Perez", height=38)
        self.entry_busqueda.pack(fill="x", pady=10)
        self.entry_busqueda.bind("<KeyRelease>", self.on_search_type)
        
        self.suggestions_frame = ctk.CTkScrollableFrame(self.col_left, height=0, fg_color="white", border_color="#E5E7EB", border_width=1)

        self.info_frame = ctk.CTkFrame(self.col_left, fg_color="#F3F4F6", corner_radius=8)
        self.info_frame.pack(fill="x", pady=20)
        self.lbl_info_nombre = ctk.CTkLabel(self.info_frame, text="Sin selección", font=("Arial", 14, "bold"), text_color="#6A7282")
        self.lbl_info_nombre.pack(pady=(15, 5))
        self.lbl_info_tipo = ctk.CTkLabel(self.info_frame, text="---", text_color="#6A7282")
        self.lbl_info_tipo.pack(pady=(0, 15))

        # DERECHA
        self.col_right = ctk.CTkFrame(self.body, fg_color="transparent"); self.col_right.grid(row=0, column=1, sticky="nsew", padx=20)
        ctk.CTkLabel(self.col_right, text="Datos del Automóvil", font=("Arial", 14, "bold"), text_color="#101828").pack(fill="x")
        
        self.entry_placas = self.crear_input(self.col_right, "Placas (7 car.)")
        self.cb_marca = ctk.CTkComboBox(self.col_right, values=self.lista_marcas, command=self.update_models); self.cb_marca.pack(fill="x", pady=5)
        self.cb_modelo = ctk.CTkComboBox(self.col_right, values=["-"]); self.cb_modelo.pack(fill="x", pady=5)
        self.entry_color = self.crear_input(self.col_right, "Color")
        self.entry_anio = self.crear_input(self.col_right, "Año")

        ctk.CTkButton(self.main_card, text="Registrar", fg_color="black", text_color="white", height=40, command=self.registrar).pack(side="bottom", pady=30)

        self.setup_navigation()

    def crear_input(self, parent, ph):
        # Validación de longitud para placas
        validate_cmd = None
        if "Placas" in ph:
            validate_cmd = (self.register(lambda s: len(s) <= 7), '%P')
            
        e = ctk.CTkEntry(parent, placeholder_text=ph, height=38, validate="key", validatecommand=validate_cmd)
        e.pack(fill="x", pady=5)
        return e

    def update_models(self, marca):
        if marca in self.datos_vehiculos:
            self.cb_modelo.configure(values=self.datos_vehiculos[marca])
            self.cb_modelo.set("Seleccionar Modelo")

    def on_search_type(self, event):
        termino = self.entry_busqueda.get()
        for w in self.suggestions_frame.winfo_children(): w.destroy()
        
        if len(termino) < 2: 
            self.suggestions_frame.pack_forget(); return

        res = Consultas_vehiculos.buscar_usuarios_like(termino)
        if res:
            self.suggestions_frame.pack(fill="x", after=self.entry_busqueda)
            self.suggestions_frame.configure(height=min(len(res)*40, 150))
            for u in res:
                # u = (id, nombre, paterno, materno, tipo)
                nombre_completo = f"{u[1]} {u[2]} {u[3]}"
                tipo_usuario = u[4]
                btn = ctk.CTkButton(
                    self.suggestions_frame, 
                    text=f"{nombre_completo} ({tipo_usuario})", 
                    fg_color="white", text_color="black", hover_color="#EEE", anchor="w", 
                    command=lambda user=u: self.seleccionar(user)
                )
                btn.pack(fill="x")
        else:
            self.suggestions_frame.pack_forget()

    def seleccionar(self, u):
        # u = (id, nombre, paterno, materno, tipo)
        uid, nombre, pat, mat, tipo = u
        
        # Validación extra por seguridad
        tipo_str = str(tipo).lower()
        if "sud" in tipo_str or "admin" in tipo_str and "administrativo" not in tipo_str:
             messagebox.showerror("Error", "No se pueden registrar vehículos a Administradores aquí.")
             return

        self.usuario_id_seleccionado = uid
        self.lbl_info_nombre.configure(text=f"{nombre} {pat} {mat}")
        self.lbl_info_tipo.configure(text=f"Tipo: {tipo} | ID: {uid}")
        self.info_frame.configure(fg_color="#DCFCE7")
        self.suggestions_frame.pack_forget()

    def registrar(self):
        if not self.usuario_id_seleccionado:
            messagebox.showerror("Error", "Seleccione un propietario.")
            return
        
        placas = self.entry_placas.get().strip().upper()
        if len(placas) != 7:
             messagebox.showerror("Error", "La placa debe tener 7 caracteres exactos.")
             return

        Consultas_vehiculos.registrar_vehiculo(
            self.cb_marca.get(), self.cb_modelo.get(), self.entry_color.get(),
            placas, self.entry_anio.get(), self.usuario_id_seleccionado
        )
        messagebox.showinfo("Éxito", "Vehículo registrado.")
        self.controller.show_frame("SudoteView")

 
    def verificar_preseleccion(self):
        d = self.controller.usuario_preseleccionado
        if d:
            self.controller.usuario_preseleccionado = None
            self.usuario_id_seleccionado = d['id']
            
            # Llenamos visualmente
            self.lbl_info_nombre.configure(text=d['nombre'], text_color="#0A0A0A")
            self.lbl_info_tipo.configure(text=f"Tipo: {d['tipo']} | ID: {d['id']}") # Usamos 'tipo'
            self.info_frame.configure(fg_color="#DCFCE7")
            
            # Foco para escribir placa directo
            self.entry_placas.focus()

    def setup_navigation(self):
        self.entry_placas.bind("<Return>", lambda e: self.entry_anio.focus())
        self.entry_anio.bind("<Return>", lambda e: self.entry_color.focus())
        self.entry_color.bind("<Return>", lambda e: self.registrar())

    def volver_menu(self):
        self.controller.show_frame(self.controller.vista_retorno)