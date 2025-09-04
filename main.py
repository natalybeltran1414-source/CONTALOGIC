import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from auth import LoginWindow, RegisterWindow, PasswordRecoveryWindow
from empleados import EmpleadosWindow
from rol_pagos import RolPagosWindow
from contabilidad import ContabilidadWindow
from usuarios import UsuariosWindow
from database import create_tables

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Contalogic - Sistema Contable")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variables de sesión
        self.logged_in = False
        self.user_id = None
        self.username = None
        self.user_role = None
        
        # Crear tablas si no existen
        create_tables()
        
        # Mostrar ventana de inicio de sesión
        self.show_login()
    
    def show_login(self):
        LoginWindow(self.root, self)
    
    def show_register(self):
        RegisterWindow(self.root, self)
    
    def show_password_recovery(self):
        PasswordRecoveryWindow(self.root, self)
    
    def login_success(self, user_id, username, role):
        self.logged_in = True
        self.user_id = user_id
        self.username = username
        self.user_role = role
        self.show_main_window()
    
    def logout(self):
        self.logged_in = False
        self.user_id = None
        self.username = None
        self.user_role = None
        self.show_login()
    
    def show_main_window(self):
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Crear menú lateral
        self.create_sidebar()
        
        # Mostrar página de inicio por defecto
        self.show_home()
    
    def create_sidebar(self):
        # Frame para el menú lateral
        sidebar = tk.Frame(self.root, bg='#2c3e50', width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Logo y título
        logo_frame = tk.Frame(sidebar, bg='#2c3e50')
        logo_frame.pack(pady=20)
        
        tk.Label(logo_frame, text="Contalogic", font=('Arial', 18, 'bold'), 
                fg='white', bg='#2c3e50').pack()
        
        tk.Label(logo_frame, text="Corporación Alfa", font=('Arial', 10), 
                fg='#ecf0f1', bg='#2c3e50').pack(pady=5)
        
        # Separador
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=10, pady=10)
        
        # Botones del menú
        menu_buttons = [
            ("Inicio", self.show_home),
            ("Registro de Empleados", self.show_empleados),
            ("Rol de Pagos", self.show_rol_pagos),
            ("Contabilidad General", self.show_contabilidad),
        ]
        
        # Solo administradores pueden acceder a Administración de Usuarios
        if self.user_role == "Administrador":
            menu_buttons.append(("Administración de Usuarios", self.show_usuarios))
        
        for text, command in menu_buttons:
            btn = tk.Button(sidebar, text=text, font=('Arial', 12), 
                          bg='#34495e', fg='white', bd=0, 
                          command=command, anchor='w', padx=20)
            btn.pack(fill=tk.X, padx=10, pady=5)
        
        # Separador
        ttk.Separator(sidebar, orient='horizontal').pack(fill=tk.X, padx=10, pady=10)
        
        # Información de usuario
        user_frame = tk.Frame(sidebar, bg='#2c3e50')
        user_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        tk.Label(user_frame, text=f"Usuario: {self.username}", 
                font=('Arial', 10), fg='white', bg='#2c3e50').pack(pady=5)
        tk.Label(user_frame, text=f"Rol: {self.user_role}", 
                font=('Arial', 10), fg='white', bg='#2c3e50').pack(pady=5)
        
        # Botones de cierre de sesión y salir
        tk.Button(user_frame, text="Cerrar Sesión", font=('Arial', 10), 
                 bg='#e74c3c', fg='white', command=self.logout).pack(pady=5, fill=tk.X, padx=10)
    
    def show_home(self):
        # Limpiar área principal
        self.clear_main_area()
        
        # Crear frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = tk.Frame(main_frame, bg='#f0f0f0')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="Bienvenido a Contalogic", 
                font=('Arial', 24, 'bold'), bg='#f0f0f0').pack()
        
        # Información de la empresa
        info_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        info_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(info_frame, text="Corporación Alfa", 
                font=('Arial', 18, 'bold'), bg='white').pack(pady=20)
        
        info_text = """
        Sistema Contable Contalogic
        
        Instrucciones de inicio:
        1. Utilice el menú lateral para navegar entre los diferentes módulos
        2. En 'Registro de Empleados' puede agregar, editar y eliminar empleados
        3. En 'Rol de Pagos' puede gestionar los pagos mensuales y anuales
        4. En 'Contabilidad General' puede ver un resumen de la contabilidad
        5. Los administradores pueden gestionar usuarios en 'Administración de Usuarios'
        
        Para cualquier consulta, contacte al departamento de Tecnología.
        """
        
        tk.Label(info_frame, text=info_text, font=('Arial', 12), 
                bg='white', justify=tk.LEFT).pack(pady=20, padx=20)
    
    def show_empleados(self):
        self.clear_main_area()
        EmpleadosWindow(self.root, self)
    
    def show_rol_pagos(self):
        self.clear_main_area()
        RolPagosWindow(self.root, self)
    
    def show_contabilidad(self):
        self.clear_main_area()
        ContabilidadWindow(self.root, self)
    
    def show_usuarios(self):
        self.clear_main_area()
        UsuariosWindow(self.root, self)
    
    def clear_main_area(self):
        # Eliminar todos los widgets excepto el sidebar
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Frame) or widget.cget('bg') != '#2c3e50':
                widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()