import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection

class UsuariosWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.current_edit_id = None
        
        # Verificar si el usuario actual es administrador
        if self.app.user_role != "Administrador":
            messagebox.showerror("Error", "No tiene permisos para acceder a esta sección")
            self.app.show_home()
            return
        
        # Frame principal
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="Administración de Usuarios", 
                font=('Arial', 18, 'bold'), bg='#f0f0f0').pack()
        
        # Tabla de usuarios
        table_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        table_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columns = ("ID", "Usuario", "Correo", "Rol", "Fecha Registro")
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        # Definir columnas
        column_widths = [50, 100, 150, 100, 120]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths[i], anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selección
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # Botones
        button_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        button_frame.pack(pady=10, padx=20, fill=tk.X)
        
        modify_btn = tk.Button(button_frame, text="Modificar", command=self.modify_user, 
                              bg='#3498db', fg='white', width=15)
        modify_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = tk.Button(button_frame, text="Eliminar", command=self.delete_user, 
                              bg='#e74c3c', fg='white', width=15)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Cargar datos
        self.load_users()
    
    def load_users(self):
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar usuarios desde la base de datos
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, usuario, correo, cargo, fecha_registro FROM usuarios ORDER BY usuario")
        usuarios = cursor.fetchall()
        conn.close()
        
        # Insertar en la tabla
        for user in usuarios:
            # Formatear fecha para mostrar solo la parte de fecha (sin hora)
            fecha_registro = user['fecha_registro']
            if fecha_registro:
                fecha_registro = fecha_registro.split()[0]  # Tomar solo la parte de la fecha
            
            self.tree.insert('', tk.END, values=(
                user['id'], user['usuario'], user['correo'], user['cargo'], fecha_registro
            ))
    
    def on_tree_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, 'values')
            if values:
                self.current_edit_id = values[0]
    
    def modify_user(self):
        if not self.current_edit_id:
            messagebox.showerror("Error", "Seleccione un usuario para modificar")
            return
        
        # Obtener información del usuario seleccionado
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE id = ?", (self.current_edit_id,))
        user = cursor.fetchone()
        conn.close()
        
        if not user:
            messagebox.showerror("Error", "Usuario no encontrado")
            return
        
        # Crear ventana de modificación
        self.modify_window = tk.Toplevel(self.root)
        self.modify_window.title("Modificar Usuario")
        self.modify_window.geometry("400x250")
        self.modify_window.configure(bg='#f0f0f0')
        self.modify_window.transient(self.root)
        self.modify_window.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(self.modify_window, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        # Título
        tk.Label(main_frame, text="Modificar Usuario", 
                font=('Arial', 16, 'bold'), bg='#f0f0f0').pack(pady=10)
        
        # Formulario
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(pady=10)
        
        tk.Label(form_frame, text="Usuario:", bg='#f0f0f0').grid(row=0, column=0, sticky='e', pady=5, padx=5)
        usuario_entry = tk.Entry(form_frame, width=25)
        usuario_entry.grid(row=0, column=1, pady=5, padx=5)
        usuario_entry.insert(0, user['usuario'])
        usuario_entry.config(state='readonly')
        
        tk.Label(form_frame, text="Correo:", bg='#f0f0f0').grid(row=1, column=0, sticky='e', pady=5, padx=5)
        correo_entry = tk.Entry(form_frame, width=25)
        correo_entry.grid(row=1, column=1, pady=5, padx=5)
        correo_entry.insert(0, user['correo'])
        
        tk.Label(form_frame, text="Rol:", bg='#f0f0f0').grid(row=2, column=0, sticky='e', pady=5, padx=5)
        role_combobox = ttk.Combobox(form_frame, values=["Administrador", "Empleado"], state="readonly", width=22)
        role_combobox.grid(row=2, column=1, pady=5, padx=5)
        role_combobox.set(user['cargo'])
        
        # Botones
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=20)
        
        save_btn = tk.Button(button_frame, text="Guardar", 
                            command=lambda: self.save_user_changes(
                                user['id'], correo_entry.get(), role_combobox.get()),
                            bg='#2ecc71', fg='white', width=12)
        save_btn.grid(row=0, column=0, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="Cancelar", 
                              command=self.modify_window.destroy,
                              bg='#95a5a6', fg='white', width=12)
        cancel_btn.grid(row=0, column=1, padx=5)
    
    def save_user_changes(self, user_id, nuevo_correo, nuevo_rol):
        if not nuevo_correo or not nuevo_rol:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                "UPDATE usuarios SET correo = ?, cargo = ? WHERE id = ?",
                (nuevo_correo, nuevo_rol, user_id)
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Usuario actualizado correctamente")
            self.modify_window.destroy()
            self.load_users()
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Error al actualizar usuario: {str(e)}")
    
    def delete_user(self):
        if not self.current_edit_id:
            messagebox.showerror("Error", "Seleccione un usuario para eliminar")
            return
        
        # No permitir eliminar el propio usuario
        if int(self.current_edit_id) == self.app.user_id:
            messagebox.showerror("Error", "No puede eliminar su propio usuario")
            return
        
        confirm = messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar este usuario?")
        if not confirm:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM usuarios WHERE id = ?", (self.current_edit_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Usuario eliminado correctamente")
            self.load_users()
            self.current_edit_id = None
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Error al eliminar usuario: {str(e)}")