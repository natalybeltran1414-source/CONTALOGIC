import tkinter as tk
from tkinter import ttk, messagebox
import re
import hashlib
import random
import smtplib
from email.mime.text import MIMEText
from database import get_db_connection
from email.mime.multipart import MIMEMultipart
import threading

# Configuración del servidor SMTP (ajusta estos valores según tu proveedor de email)
SMTP_CONFIG = {
    'server': 'smtp.gmail.com',  # Para Gmail
    'port': 587,
    'username': 'davidorbep@gmail.com',  # Cambia por tu email
    'password': 'adte shun dffa aqcr',  # Cambia por tu contraseña de aplicación
    'from_email': 'davidorbep@gmail.com',
    'from_name': 'Sistema Contalogic'
}

# Función para configurar el SMTP (debes configurar esto con tus datos)
def setup_smtp_config():
    """Configura los datos del servidor SMTP"""
    # INSTRUCCIONES: 
    # 1. Para Gmail: ve a https://myaccount.google.com/apppasswords
    # 2. Genera una contraseña de aplicación
    # 3. Completa los datos abajo
    
    SMTP_CONFIG['username'] = 'davidorbep@gmail.com'  # Tu correo Gmail
    SMTP_CONFIG['password'] = 'adte shun dffa aqcr'  # Contraseña de aplicación de 16 dígitos
    SMTP_CONFIG['from_email'] = 'davidorbep@gmail.com'
    SMTP_CONFIG['from_name'] = 'Sistema Contalogic'
    
    return True

# Verificar si el SMTP está configurado
def is_smtp_configured():
    return SMTP_CONFIG['username'] != 'tucorreo@gmail.com' and SMTP_CONFIG['password'] != 'tucontraseña_de_aplicacion'

def send_recovery_email(to_email, recovery_code):
    """Enviar email de recuperación real"""
    if not is_smtp_configured():
        # Modo simulado (para pruebas)
        print(f"SIMULACIÓN: Email enviado a {to_email} con código: {recovery_code}")
        print("Para enviar emails reales, configura SMTP_CONFIG en auth.py")
        return True
    
    try:
        # Crear mensaje
        msg = MIMEMultipart()
        msg['From'] = f"{SMTP_CONFIG['from_name']} <{SMTP_CONFIG['from_email']}>"
        msg['To'] = to_email
        msg['Subject'] = "Código de Recuperación - Contalogic"
        
        # Cuerpo del mensaje
        body = f"""
        <h2>Recuperación de Contraseña - Contalogic</h2>
        <p>Has solicitado restablecer tu contraseña en el sistema Contalogic.</p>
        <p>Tu código de verificación es: <strong>{recovery_code}</strong></p>
        <p>Ingresa este código en el sistema para continuar con el proceso de recuperación.</p>
        <p><em>Este código expira en 10 minutos.</em></p>
        <br>
        <p>Si no solicitaste este cambio, ignora este mensaje.</p>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Conectar y enviar
        server = smtplib.SMTP(SMTP_CONFIG['server'], SMTP_CONFIG['port'])
        server.starttls()
        server.login(SMTP_CONFIG['username'], SMTP_CONFIG['password'])
        server.send_message(msg)
        server.quit()
        
        print(f"Email de recuperación enviado a {to_email}")
        return True
        
    except Exception as e:
        print(f"Error enviando email: {e}")
        # Fallback a modo simulado
        print(f"SIMULACIÓN: Código para {to_email}: {recovery_code}")
        return True

def get_email_by_username(username):
    """Obtener el correo electrónico asociado a un usuario"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT correo FROM usuarios WHERE usuario = ?", (username,))
        result = cursor.fetchone()
        return result['correo'] if result else None
    except Exception as e:
        print(f"Error buscando email: {e}")
        return None
    finally:
        conn.close()

class LoginWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configurar ventana de login
        self.root.title("Contalogic - Inicio de Sesión")
        self.root.geometry("500x400")
        self.root.configure(bg='#f0f0f0')
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        # Título
        title_label = tk.Label(main_frame, text="Contalogic", 
                              font=('Arial', 24, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        subtitle_label = tk.Label(main_frame, text="Corporación Alfa", 
                                 font=('Arial', 12), bg='#f0f0f0')
        subtitle_label.pack(pady=5)
        
        # Formulario de login
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Usuario:", bg='#f0f0f0').grid(row=0, column=0, sticky='e', pady=10, padx=5)
        self.username_entry = tk.Entry(form_frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=10, padx=5)
        
        tk.Label(form_frame, text="Contraseña:", bg='#f0f0f0').grid(row=1, column=0, sticky='e', pady=10, padx=5)
        self.password_entry = tk.Entry(form_frame, width=30, show='*')
        self.password_entry.grid(row=1, column=1, pady=10, padx=5)
        
        tk.Label(form_frame, text="Cargo:", bg='#f0f0f0').grid(row=2, column=0, sticky='e', pady=10, padx=5)
        self.role_combobox = ttk.Combobox(form_frame, values=["Administrador", "Empleado"], state="readonly", width=27)
        self.role_combobox.grid(row=2, column=1, pady=10, padx=5)
        
        # Botones
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        login_btn = tk.Button(button_frame, text="Iniciar Sesión", command=self.login, 
                             bg='#3498db', fg='white', width=15)
        login_btn.grid(row=0, column=0, padx=10)
        
        register_btn = tk.Button(button_frame, text="Registrarse", command=self.app.show_register, 
                                bg='#2ecc71', fg='white', width=15)
        register_btn.grid(row=0, column=1, padx=10)
        
        recovery_btn = tk.Button(button_frame, text="Recuperar Contraseña", command=self.app.show_password_recovery, 
                                bg='#e67e22', fg='white', width=15)
        recovery_btn.grid(row=1, column=0, columnspan=2, pady=10)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.login())
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        role = self.role_combobox.get()
        
        if not username or not password or not role:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, usuario, cargo FROM usuarios WHERE usuario = ? AND contraseña = ? AND cargo = ?",
            (username, hashed_password, role)
        )
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.app.login_success(user['id'], user['usuario'], user['cargo'])
        else:
            messagebox.showerror("Error", "Credenciales incorrectas")

class RegisterWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.password_valid = False
        
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configurar ventana de registro
        self.root.title("Contalogic - Registro de Usuario")
        self.root.geometry("500x550")
        self.root.configure(bg='#f0f0f0')
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=20)
        
        # Título
        title_label = tk.Label(main_frame, text="Registro de Usuario", 
                              font=('Arial', 18, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Formulario de registro
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(pady=10)
        
        # Campos del formulario
        fields = [
            ("Usuario:", "usuario_entry"),
            ("Contraseña:", "password_entry"),
            ("Confirmar Contraseña:", "confirm_password_entry"),
            ("Cargo:", "role_combobox"),
            ("Correo Electrónico:", "email_entry")
        ]
        
        self.entries = {}
        self.eye_buttons = {}
        
        for i, (label, name) in enumerate(fields):
            tk.Label(form_frame, text=label, bg='#f0f0f0').grid(row=i, column=0, sticky='e', pady=8, padx=5)
            
            if name == "role_combobox":
                entry = ttk.Combobox(form_frame, values=["Administrador", "Empleado"], state="readonly", width=27)
                entry.grid(row=i, column=1, pady=8, padx=5)
                # Bind para detectar cuando se selecciona un cargo
                entry.bind('<<ComboboxSelected>>', lambda e: self.update_register_button_state())
            elif "password" in name:
                # Frame para contraseña con botón de visibilidad
                pass_frame = tk.Frame(form_frame, bg='#f0f0f0')
                pass_frame.grid(row=i, column=1, pady=8, padx=5, sticky='ew')
                
                entry = tk.Entry(pass_frame, width=25, show='*')
                entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
                
                # Botón de ojo con emoji
                eye_btn = tk.Button(pass_frame, text="👁️", 
                                   command=lambda n=name: self.toggle_password_visibility(n),
                                   bg='#f0f0f0', bd=1, relief=tk.RAISED, cursor="hand2", 
                                   font=('Arial', 10), width=3)
                eye_btn.pack(side=tk.RIGHT)
                self.eye_buttons[name] = eye_btn
                
                # Bind para validación en tiempo real
                entry.bind('<KeyRelease>', lambda e: self.validate_password_strength())
            else:
                entry = tk.Entry(form_frame, width=30)
                entry.grid(row=i, column=1, pady=8, padx=5)
                # Bind para validación en tiempo real
                entry.bind('<KeyRelease>', lambda e: self.update_register_button_state())
            
            self.entries[name] = entry
        
        # Indicador de fortaleza de contraseña
        self.password_strength_label = tk.Label(form_frame, text="", font=('Arial', 8), bg='#f0f0f0')
        self.password_strength_label.grid(row=len(fields), column=1, sticky='w', pady=2)
        
        # Información de contraseña
        pass_info = tk.Label(form_frame, 
                            text="La contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula y un número",
                            font=('Arial', 8), bg='#f0f0f0', fg='#666666', wraplength=350)
        pass_info.grid(row=len(fields)+1, column=0, columnspan=2, pady=5)
        
        # Botones
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        self.register_btn = tk.Button(button_frame, text="Registrarse", command=self.register, 
                                bg='#cccccc', fg='white', width=15, state='disabled')
        self.register_btn.grid(row=0, column=0, padx=10)
        
        back_btn = tk.Button(button_frame, text="Volver al Login", command=self.app.show_login, 
                            bg='#95a5a6', fg='white', width=15)
        back_btn.grid(row=0, column=1, padx=10)
        
        # Forzar una validación inicial
        self.update_register_button_state()
    
    def toggle_password_visibility(self, field_name):
        """Alternar la visibilidad de la contraseña"""
        entry = self.entries[field_name]
        eye_btn = self.eye_buttons[field_name]
        
        if entry.cget('show') == '*':
            entry.config(show='')
            eye_btn.config(bg='#e0e0e0')
        else:
            entry.config(show='*')
            eye_btn.config(bg='#f0f0f0')
    
    def validate_password_strength(self):
        """Validar la fortaleza de la contraseña"""
        password = self.entries['password_entry'].get()
        confirm_password = self.entries['confirm_password_entry'].get()
        
        # Verificar longitud
        length_ok = len(password) >= 8
        # Verificar mayúscula
        uppercase_ok = bool(re.search(r'[A-Z]', password)) if password else False
        # Verificar minúscula
        lowercase_ok = bool(re.search(r'[a-z]', password)) if password else False
        # Verificar número
        number_ok = bool(re.search(r'[0-9]', password)) if password else False
        
        # Verificar confirmación de contraseña
        confirm_ok = password == confirm_password and password != ""
        
        # Actualizar indicador visual
        if not password:
            self.password_strength_label.config(text="", fg='black')
            self.password_valid = False
        elif length_ok and uppercase_ok and lowercase_ok and number_ok and confirm_ok:
            self.password_strength_label.config(text="✓ Contraseña segura", fg='green')
            self.password_valid = True
        else:
            issues = []
            if not length_ok:
                issues.append("8+ caracteres")
            if not uppercase_ok:
                issues.append("mayúscula")
            if not lowercase_ok:
                issues.append("minúscula")
            if not number_ok:
                issues.append("número")
            if not confirm_ok and password and confirm_password:
                self.password_strength_label.config(text="Las contraseñas no coinciden", fg='red')
                self.password_valid = False
                self.update_register_button_state()
                return
            
            self.password_strength_label.config(text=f"Falta: {', '.join(issues)}", fg='red')
            self.password_valid = False
        
        # Habilitar o deshabilitar botón de registro
        self.update_register_button_state()
    
    def update_register_button_state(self):
        """Actualizar el estado del botón de registro"""
        # Verificar si todos los campos están completos y la contraseña es válida
        all_fields_filled = all([
            self.entries['usuario_entry'].get().strip(),
            self.entries['password_entry'].get(),
            self.entries['confirm_password_entry'].get(),
            self.entries['role_combobox'].get(),
            self.entries['email_entry'].get().strip()
        ])
        
        # Debug: imprimir estado de validación
        print(f"Campos llenos: {all_fields_filled}")
        print(f"Contraseña válida: {self.password_valid}")
        print(f"Usuario: {self.entries['usuario_entry'].get()}")
        print(f"Correo: {self.entries['email_entry'].get()}")
        print(f"Cargo: {self.entries['role_combobox'].get()}")
        
        if all_fields_filled and self.password_valid:
            self.register_btn.config(state='normal', bg='#2ecc71')
            print("Botón HABILITADO")
        else:
            self.register_btn.config(state='disabled', bg='#cccccc')
            print("Botón DESHABILITADO")
    
    def validate_email(self, email):
        """Validar formato de email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def register(self):
        """Registrar nuevo usuario"""
        # Obtener datos del formulario
        usuario = self.entries['usuario_entry'].get().strip()
        password = self.entries['password_entry'].get()
        confirm_password = self.entries['confirm_password_entry'].get()
        cargo = self.entries['role_combobox'].get()
        email = self.entries['email_entry'].get().strip()
        
        print(f"Intentando registrar: {usuario}, {email}, {cargo}")
        
        # Validar campos vacíos
        if not all([usuario, password, confirm_password, cargo, email]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        # Validar email
        if not self.validate_email(email):
            messagebox.showerror("Error", "Formato de correo electrónico inválido")
            return
        
        # Validar contraseña
        if not self.password_valid:
            messagebox.showerror("Error", "La contraseña no cumple con los requisitos de seguridad")
            return
        
        # Validar que las contraseñas coincidan
        if password != confirm_password:
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
        
        # Validar que el usuario no exista
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM usuarios WHERE usuario = ? OR correo = ?", 
                          (usuario, email))
            count = cursor.fetchone()[0]
            if count > 0:
                messagebox.showerror("Error", "El usuario o correo ya existen")
                return
            
            # Hash de la contraseña
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            
            # Insertar usuario
            cursor.execute(
                "INSERT INTO usuarios (usuario, contraseña, cargo, correo) VALUES (?, ?, ?, ?)",
                (usuario, hashed_password, cargo, email)
            )
            conn.commit()
            messagebox.showinfo("Éxito", "Usuario registrado correctamente")
            self.app.show_login()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar usuario: {str(e)}")
            print(f"Error en registro: {str(e)}")
        finally:
            conn.close()

class PasswordRecoveryWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.recovery_code = None
        self.user_email = None
        self.username = None
        self.step = 1
        
        # Configurar SMTP si no está configurado
        if not is_smtp_configured():
            print("ADVERTENCIA: SMTP no configurado. Usando modo simulado.")
            print("Para emails reales, ejecuta: setup_smtp_config()")
        
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configurar ventana de recuperación
        self.root.title("Contalogic - Recuperación de Contraseña")
        self.root.geometry("500x450")
        self.root.configure(bg='#f0f0f0')
        
        # Frame principal
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        # Mostrar paso inicial
        self.show_username_step()
    
    def show_username_step(self):
        self.step = 1
        # Limpiar frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # Título
        title_label = tk.Label(self.main_frame, text="Recuperación de Contraseña - Paso 1 de 3", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Instrucciones
        instructions = tk.Label(self.main_frame, 
                               text="Ingrese su nombre de usuario para recibir un código de verificación",
                               font=('Arial', 10), bg='#f0f0f0', wraplength=400)
        instructions.pack(pady=10)
        
        # Formulario de usuario
        form_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Usuario:", bg='#f0f0f0').grid(row=0, column=0, sticky='e', pady=10, padx=5)
        self.username_entry = tk.Entry(form_frame, width=30)
        self.username_entry.grid(row=0, column=1, pady=10, padx=5)
        
        # Botones
        button_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        send_btn = tk.Button(button_frame, text="Enviar Código", command=self.send_recovery_code, 
                            bg='#3498db', fg='white', width=15)
        send_btn.grid(row=0, column=0, padx=10)
        
        back_btn = tk.Button(button_frame, text="Volver al Login", command=self.app.show_login, 
                            bg='#95a5a6', fg='white', width=15)
        back_btn.grid(row=0, column=1, padx=10)
    
    def show_code_step(self):
        self.step = 2
        # Limpiar frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # Título
        title_label = tk.Label(self.main_frame, text="Recuperación de Contraseña - Paso 2 de 3", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Instrucciones
        instructions = tk.Label(self.main_frame, 
                               text=f"Se ha enviado un código de verificación al correo asociado a '{self.username}'. Ingrese el código a continuación:",
                               font=('Arial', 10), bg='#f0f0f0', wraplength=400)
        instructions.pack(pady=10)
        
        # Información del correo (pero no mostramos el correo completo por seguridad)
        email_display = self.user_email[0:3] + "***" + self.user_email[self.user_email.find('@'):]
        email_label = tk.Label(self.main_frame, 
                              text=f"Correo: {email_display}",
                              font=('Arial', 9), bg='#f0f0f0', fg='#666666')
        email_label.pack(pady=5)
        
        # Formulario de código
        form_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Código de Verificación:", bg='#f0f0f0').grid(row=0, column=0, sticky='e', pady=10, padx=5)
        self.code_entry = tk.Entry(form_frame, width=30)
        self.code_entry.grid(row=0, column=1, pady=10, padx=5)
        
        # Botones
        button_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        verify_btn = tk.Button(button_frame, text="Verificar Código", command=self.verify_code, 
                              bg='#3498db', fg='white', width=15)
        verify_btn.grid(row=0, column=0, padx=10)
        
        resend_btn = tk.Button(button_frame, text="Reenviar Código", command=self.send_recovery_code, 
                              bg='#e67e22', fg='white', width=15)
        resend_btn.grid(row=0, column=1, padx=10)
        
        back_btn = tk.Button(button_frame, text="Volver", command=self.show_username_step, 
                            bg='#95a5a6', fg='white', width=15)
        back_btn.grid(row=1, column=0, columnspan=2, pady=10)
    
    def show_password_step(self):
        self.step = 3
        # Limpiar frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # Título
        title_label = tk.Label(self.main_frame, text="Recuperación de Contraseña - Paso 3 de 3", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Instrucciones
        instructions = tk.Label(self.main_frame, 
                               text=f"Ingrese su nueva contraseña para el usuario '{self.username}':",
                               font=('Arial', 10), bg='#f0f0f0', wraplength=400)
        instructions.pack(pady=10)
        
        # Formulario de nueva contraseña
        form_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        form_frame.pack(pady=20)
        
        tk.Label(form_frame, text="Nueva Contraseña:", bg='#f0f0f0').grid(row=0, column=0, sticky='e', pady=10, padx=5)
        
        # Frame para contraseña con botón de visibilidad
        pass_frame = tk.Frame(form_frame, bg='#f0f0f0')
        pass_frame.grid(row=0, column=1, pady=10, padx=5, sticky='ew')
        
        self.new_password_entry = tk.Entry(pass_frame, width=25, show='*')
        self.new_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.new_password_entry.bind('<KeyRelease>', self.validate_new_password_strength)
        
        # Botón de visibilidad con emoji
        self.eye_btn_new = tk.Button(pass_frame, text="👁️", command=self.toggle_new_password_visibility,
                                   bg='#f0f0f0', bd=1, relief=tk.RAISED, cursor="hand2", 
                                   font=('Arial', 10), width=3)
        self.eye_btn_new.pack(side=tk.RIGHT)
        
        tk.Label(form_frame, text="Confirmar Contraseña:", bg='#f0f0f0').grid(row=1, column=0, sticky='e', pady=10, padx=5)
        
        # Frame para confirmar contraseña con botón de visibilidad
        confirm_pass_frame = tk.Frame(form_frame, bg='#f0f0f0')
        confirm_pass_frame.grid(row=1, column=1, pady=10, padx=5, sticky='ew')
        
        self.confirm_new_password_entry = tk.Entry(confirm_pass_frame, width=25, show='*')
        self.confirm_new_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.confirm_new_password_entry.bind('<KeyRelease>', self.validate_new_password_strength)
        
        # Botón de visibilidad con emoji
        self.eye_btn_confirm = tk.Button(confirm_pass_frame, text="👁️", command=self.toggle_confirm_password_visibility,
                                       bg='#f0f0f0', bd=1, relief=tk.RAISED, cursor="hand2", 
                                       font=('Arial', 10), width=3)
        self.eye_btn_confirm.pack(side=tk.RIGHT)
        
        # Indicador de fortaleza de contraseña
        self.password_strength_label = tk.Label(form_frame, text="", font=('Arial', 8), bg='#f0f0f0')
        self.password_strength_label.grid(row=2, column=1, sticky='w', pady=2)
        
        # Información de contraseña
        pass_info = tk.Label(form_frame, 
                            text="La contraseña debe tener al menos 8 caracteres, una mayúscula, una minúscula y un número",
                            font=('Arial', 8), bg='#f0f0f0', fg='#666666')
        pass_info.grid(row=3, column=0, columnspan=2, pady=5)
        
        # Botones
        button_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        self.change_btn = tk.Button(button_frame, text="Cambiar Contraseña", command=self.change_password, 
                                   bg='#cccccc', fg='white', width=15, state='disabled')
        self.change_btn.grid(row=0, column=0, padx=10)
        
        back_btn = tk.Button(button_frame, text="Volver", command=self.show_code_step, 
                            bg='#95a5a6', fg='white', width=15)
        back_btn.grid(row=0, column=1, padx=10)
        
        # Variables para controlar la visibilidad
        self.new_password_visible = False
        self.confirm_password_visible = False
        self.new_password_valid = False
    
    def send_recovery_code(self):
        if self.step == 1:
            username = self.username_entry.get().strip()
        else:
            username = self.username
        
        if not username:
            messagebox.showerror("Error", "Por favor ingrese su nombre de usuario")
            return
        
        # Buscar el correo asociado al usuario
        user_email = get_email_by_username(username)
        
        if not user_email:
            # Por seguridad, no revelamos si el usuario existe o no
            messagebox.showinfo("Información", 
                              "Si el usuario existe, se ha enviado un código de verificación a su correo registrado.")
            # Simulamos el envío aunque el usuario no exista
            self.recovery_code = str(random.randint(100000, 999999))
            self.username = username
            self.user_email = "usuario@ejemplo.com"  # Placeholder
            self.show_code_step()
            return
        
        # Guardar información del usuario
        self.username = username
        self.user_email = user_email
        
        # Generar código de recuperación (6 dígitos)
        self.recovery_code = str(random.randint(100000, 999999))
        
        # Enviar código por correo (en un hilo para no bloquear la interfaz)
        def send_email_thread():
            success = send_recovery_email(user_email, self.recovery_code)
            if success:
                messagebox.showinfo("Éxito", 
                                  f"Se ha enviado un código de verificación al correo asociado a '{username}'")
            else:
                messagebox.showerror("Error", "No se pudo enviar el correo. Intenta nuevamente.")
        
        # Ejecutar en un hilo separado
        threading.Thread(target=send_email_thread, daemon=True).start()
        
        # Mostrar siguiente paso
        self.show_code_step()
    
    def verify_code(self):
        code = self.code_entry.get().strip()
        
        if not code:
            messagebox.showerror("Error", "Por favor ingrese el código de verificación")
            return
        
        if code != self.recovery_code:
            messagebox.showerror("Error", "Código de verificación incorrecto")
            return
        
        # Mostrar siguiente paso
        self.show_password_step()
    
    def toggle_new_password_visibility(self):
        if self.new_password_entry.cget('show') == '*':
            self.new_password_entry.config(show='')
            self.eye_btn_new.config(bg='#e0e0e0')
        else:
            self.new_password_entry.config(show='*')
            self.eye_btn_new.config(bg='#f0f0f0')
    
    def toggle_confirm_password_visibility(self):
        if self.confirm_new_password_entry.cget('show') == '*':
            self.confirm_new_password_entry.config(show='')
            self.eye_btn_confirm.config(bg='#e0e0e0')
        else:
            self.confirm_new_password_entry.config(show='*')
            self.eye_btn_confirm.config(bg='#f0f0f0')
    
    def validate_new_password_strength(self, event=None):
        password = self.new_password_entry.get()
        
        # Verificar longitud
        length_ok = len(password) >= 8
        # Verificar mayúscula
        uppercase_ok = bool(re.search(r'[A-Z]', password)) if password else False
        # Verificar minúscula
        lowercase_ok = bool(re.search(r'[a-z]', password)) if password else False
        # Verificar número
        number_ok = bool(re.search(r'[0-9]', password)) if password else False
        
        # Verificar confirmación de contraseña
        confirm_password = self.confirm_new_password_entry.get()
        confirm_ok = password == confirm_password and password != ""
        
        # Actualizar indicador visual
        if not password:
            self.password_strength_label.config(text="", fg='black')
            self.new_password_valid = False
        elif length_ok and uppercase_ok and lowercase_ok and number_ok and confirm_ok:
            self.password_strength_label.config(text="✓ Contraseña segura", fg='green')
            self.new_password_valid = True
        else:
            issues = []
            if not length_ok:
                issues.append("8+ caracteres")
            if not uppercase_ok:
                issues.append("mayúscula")
            if not lowercase_ok:
                issues.append("minúscula")
            if not number_ok:
                issues.append("número")
            if not confirm_ok and password and confirm_password:
                self.password_strength_label.config(text="Las contraseñas no coinciden", fg='red')
                self.new_password_valid = False
                self.change_btn.config(state='disabled', bg='#cccccc')
                return
            
            self.password_strength_label.config(text=f"Falta: {', '.join(issues)}", fg='red')
            self.new_password_valid = False
        
        # Habilitar o deshabilitar botón de cambio
        if self.new_password_valid:
            self.change_btn.config(state='normal', bg='#2ecc71')
        else:
            self.change_btn.config(state='disabled', bg='#cccccc')
    
    def change_password(self):
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_new_password_entry.get()
        
        if not new_password or not confirm_password:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        if not self.new_password_valid:
            messagebox.showerror("Error", "La contraseña no cumple con los requisitos de seguridad")
            return
        
        if new_password != confirm_password:
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
        
        # Actualizar contraseña en la base de datos
        hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Verificar que el usuario existe
            cursor.execute("SELECT id FROM usuarios WHERE usuario = ?", (self.username,))
            user = cursor.fetchone()
            
            if user:
                # Actualizar contraseña
                cursor.execute(
                    "UPDATE usuarios SET contraseña = ? WHERE usuario = ?",
                    (hashed_password, self.username)
                )
                conn.commit()
                messagebox.showinfo("Éxito", "Contraseña actualizada correctamente")
            else:
                # Por seguridad, mostramos mensaje genérico
                messagebox.showinfo("Información", "Proceso completado")
            
            self.app.show_login()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar contraseña: {str(e)}")
        finally:
            conn.close()

            