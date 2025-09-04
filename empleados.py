import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import get_db_connection

class EmpleadosWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.current_edit_id = None
        
        # Frame principal
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="Registro de Empleados", 
                font=('Arial', 18, 'bold'), bg='#f0f0f0').pack()
        
        # Formulario de empleados
        form_frame = tk.Frame(self.main_frame, bg='white', relief=tk.RAISED, bd=1)
        form_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Campos del formulario
        fields = [
            ("Nombres:", "nombres_entry"),
            ("Apellidos:", "apellidos_entry"),
            ("Cédula:", "cedula_entry"),
            ("Correo Electrónico:", "correo_entry"),
            ("Cargo:", "cargo_combobox"),
            ("Salario:", "salario_entry"),
            ("Fecha de Ingreso (YYYY-MM-DD):", "fecha_ingreso_entry")
        ]
        
        self.entries = {}
        for i, (label, name) in enumerate(fields):
            tk.Label(form_frame, text=label, bg='white').grid(row=i, column=0, sticky='e', pady=5, padx=5)
            if name == "cargo_combobox":
                entry = ttk.Combobox(form_frame, values=[
                    "Dirección General", "Finanzas", "Operaciones", "Recursos Humanos", 
                    "Marketing", "Tecnología", "Ventas", "Contabilidad"
                ], state="readonly", width=30)
            else:
                entry = tk.Entry(form_frame, width=33)
            entry.grid(row=i, column=1, pady=5, padx=5)
            self.entries[name] = entry
        
        # Botones del formulario
        button_frame = tk.Frame(form_frame, bg='white')
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=10)
        
        add_btn = tk.Button(button_frame, text="Agregar", command=self.add_empleado, 
                           bg='#2ecc71', fg='white', width=12)
        add_btn.grid(row=0, column=0, padx=5)
        
        edit_btn = tk.Button(button_frame, text="Editar", command=self.edit_empleado, 
                            bg='#3498db', fg='white', width=12)
        edit_btn.grid(row=0, column=1, padx=5)
        
        delete_btn = tk.Button(button_frame, text="Eliminar", command=self.delete_empleado, 
                              bg='#e74c3c', fg='white', width=12)
        delete_btn.grid(row=0, column=2, padx=5)
        
        clear_btn = tk.Button(button_frame, text="Limpiar", command=self.clear_form, 
                             bg='#95a5a6', fg='white', width=12)
        clear_btn.grid(row=0, column=3, padx=5)
        
        # Tabla de empleados
        table_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        table_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columns = ("ID", "Nombres", "Apellidos", "Cédula", "Correo", "Cargo", "Salario", "Fecha Ingreso")
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        # Definir columnas
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selección
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # Cargar datos
        self.load_empleados()
    
    def load_empleados(self):
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar empleados desde la base de datos
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM empleados WHERE activo = 1 ORDER BY apellidos, nombres")
        empleados = cursor.fetchall()
        conn.close()
        
        # Insertar en la tabla
        for emp in empleados:
            self.tree.insert('', tk.END, values=(
                emp['id'], emp['nombres'], emp['apellidos'], emp['cedula'],
                emp['correo'], emp['cargo'], f"${emp['salario']:.2f}", emp['fecha_ingreso']
            ))
    
    def on_tree_select(self, event):
        selected = self.tree.focus()
        if selected:
            values = self.tree.item(selected, 'values')
            if values:
                self.current_edit_id = values[0]
                self.entries['nombres_entry'].delete(0, tk.END)
                self.entries['nombres_entry'].insert(0, values[1])
                self.entries['apellidos_entry'].delete(0, tk.END)
                self.entries['apellidos_entry'].insert(0, values[2])
                self.entries['cedula_entry'].delete(0, tk.END)
                self.entries['cedula_entry'].insert(0, values[3])
                self.entries['correo_entry'].delete(0, tk.END)
                self.entries['correo_entry'].insert(0, values[4])
                self.entries['cargo_combobox'].set(values[5])
                self.entries['salario_entry'].delete(0, tk.END)
                self.entries['salario_entry'].insert(0, values[6].replace('$', ''))
                self.entries['fecha_ingreso_entry'].delete(0, tk.END)
                self.entries['fecha_ingreso_entry'].insert(0, values[7])
    
    def clear_form(self):
        self.current_edit_id = None
        for entry in self.entries.values():
            if isinstance(entry, ttk.Combobox):
                entry.set('')
            else:
                entry.delete(0, tk.END)
    
    def validate_form(self):
        nombres = self.entries['nombres_entry'].get()
        apellidos = self.entries['apellidos_entry'].get()
        cedula = self.entries['cedula_entry'].get()
        correo = self.entries['correo_entry'].get()
        cargo = self.entries['cargo_combobox'].get()
        salario = self.entries['salario_entry'].get()
        fecha_ingreso = self.entries['fecha_ingreso_entry'].get()
        
        if not all([nombres, apellidos, cedula, correo, cargo, salario, fecha_ingreso]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return False
        
        try:
            salario_val = float(salario)
            if salario_val <= 0:
                messagebox.showerror("Error", "El salario debe ser mayor a 0")
                return False
        except ValueError:
            messagebox.showerror("Error", "El salario debe ser un número válido")
            return False
        
        try:
            datetime.strptime(fecha_ingreso, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "La fecha debe estar en formato YYYY-MM-DD")
            return False
        
        return True
    
    def add_empleado(self):
        if not self.validate_form():
            return
        
        nombres = self.entries['nombres_entry'].get()
        apellidos = self.entries['apellidos_entry'].get()
        cedula = self.entries['cedula_entry'].get()
        correo = self.entries['correo_entry'].get()
        cargo = self.entries['cargo_combobox'].get()
        salario = float(self.entries['salario_entry'].get())
        fecha_ingreso = self.entries['fecha_ingreso_entry'].get()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verificar si la cédula ya existe
        cursor.execute("SELECT COUNT(*) FROM empleados WHERE cedula = ? AND activo = 1", (cedula,))
        if cursor.fetchone()[0] > 0:
            conn.close()
            messagebox.showerror("Error", "Ya existe un empleado con esta cédula")
            return
        
        try:
            cursor.execute(
                "INSERT INTO empleados (nombres, apellidos, cedula, correo, cargo, salario, fecha_ingreso) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (nombres, apellidos, cedula, correo, cargo, salario, fecha_ingreso)
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Empleado agregado correctamente")
            self.clear_form()
            self.load_empleados()
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Error al agregar empleado: {str(e)}")
    
    def edit_empleado(self):
        if not self.current_edit_id:
            messagebox.showerror("Error", "Seleccione un empleado para editar")
            return
        
        if not self.validate_form():
            return
        
        nombres = self.entries['nombres_entry'].get()
        apellidos = self.entries['apellidos_entry'].get()
        cedula = self.entries['cedula_entry'].get()
        correo = self.entries['correo_entry'].get()
        cargo = self.entries['cargo_combobox'].get()
        salario = float(self.entries['salario_entry'].get())
        fecha_ingreso = self.entries['fecha_ingreso_entry'].get()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verificar si la cédula ya existe en otro empleado
        cursor.execute("SELECT COUNT(*) FROM empleados WHERE cedula = ? AND id != ? AND activo = 1", (cedula, self.current_edit_id))
        if cursor.fetchone()[0] > 0:
            conn.close()
            messagebox.showerror("Error", "Ya existe otro empleado con esta cédula")
            return
        
        try:
            cursor.execute(
                "UPDATE empleados SET nombres = ?, apellidos = ?, cedula = ?, correo = ?, cargo = ?, salario = ?, fecha_ingreso = ? WHERE id = ?",
                (nombres, apellidos, cedula, correo, cargo, salario, fecha_ingreso, self.current_edit_id)
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Empleado actualizado correctamente")
            self.clear_form()
            self.load_empleados()
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Error al actualizar empleado: {str(e)}")
    
    def delete_empleado(self):
        if not self.current_edit_id:
            messagebox.showerror("Error", "Seleccione un empleado para eliminar")
            return
        
        confirm = messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar este empleado?")
        if not confirm:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Marcar como inactivo en lugar de eliminar
            cursor.execute("UPDATE empleados SET activo = 0 WHERE id = ?", (self.current_edit_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Empleado eliminado correctamente")
            self.clear_form()
            self.load_empleados()
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Error al eliminar empleado: {str(e)}")