import customtkinter as ctk
from tkinter import messagebox
from model.vehiculos import Consultas_vehiculos

class GestionVehiculosView(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.configure(fg_color="#F9FAFB")

        # HEADER
        self.header = ctk.CTkFrame(self, fg_color="white", height=80)
        self.header.pack(fill="x", padx=30, pady=30)
        ctk.CTkLabel(self.header, text="Gestión de Vehículos", font=("Arial", 24, "bold"), text_color="#111827").pack(side="left", padx=20, pady=20)
        ctk.CTkButton(self.header, text="Volver", fg_color="white", text_color="black", border_color="#E5E7EB", border_width=1, command=self.volver).pack(side="right", padx=20)
        
        # BOTÓN AÑADIR NUEVO
        ctk.CTkButton(self.header, text="+ Nuevo Vehículo", fg_color="#2B7FFF", font=("Arial", 14, "bold"), command=self.ir_registro).pack(side="right", padx=10)

        # TABLA
        self.table_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        self.cargar_datos()

    def cargar_datos(self):
        for widget in self.table_frame.winfo_children(): widget.destroy()
        
        headers = ["Placa", "Marca", "Modelo", "Propietario", "Acciones"]
        for i, h in enumerate(headers):
            w = 150 if h=="Propietario" else 100
            ctk.CTkLabel(self.table_frame, text=h, font=("Arial", 12, "bold"), text_color="gray", width=w, anchor="w").grid(row=0, column=i, padx=10, pady=10, sticky="w")

        datos = Consultas_vehiculos.obtener_todos_detallado()
        for i, (vid, placa, marca, modelo, dueno) in enumerate(datos):
            r = i + 1
            ctk.CTkLabel(self.table_frame, text=placa, text_color="black", font=("Courier", 14, "bold")).grid(row=r, column=0, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=marca, text_color="black").grid(row=r, column=1, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=modelo, text_color="black").grid(row=r, column=2, padx=10, pady=5, sticky="w")
            ctk.CTkLabel(self.table_frame, text=dueno, text_color="black").grid(row=r, column=3, padx=10, pady=5, sticky="w")
            
            ctk.CTkButton(self.table_frame, text="Eliminar", fg_color="#FEE2E2", text_color="#DC2626", width=80, height=25,
                          command=lambda id=vid: self.eliminar(id)).grid(row=r, column=4, padx=10, pady=5)

    def eliminar(self, vid):
        if messagebox.askyesno("Confirmar", "¿Eliminar este vehículo?"):
            if Consultas_vehiculos.eliminar_vehiculo(vid): self.cargar_datos()

    def ir_registro(self):
        self.controller.show_frame("RegistrarVehiculo")

    def volver(self):
        self.controller.show_frame(self.controller.vista_retorno)