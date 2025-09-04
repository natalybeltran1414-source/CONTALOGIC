import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import get_db_connection

class RolPagosWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.current_empleado_id = None
        self.empleados = []
        
        # Frame principal
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="Gestión de Rol de Pagos", 
                font=('Arial', 18, 'bold'), bg='#f0f0f0').pack()
        
        # Frame de selección de empleado
        selection_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        selection_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(selection_frame, text="Seleccionar Empleado:", bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        
        # Combobox para seleccionar empleado
        self.empleado_combobox = ttk.Combobox(selection_frame, width=30, state="readonly")
        self.empleado_combobox.pack(side=tk.LEFT, padx=5)
        self.empleado_combobox.bind('<<ComboboxSelected>>', self.on_empleado_selected)
        
        # Botón para abrir formulario de nuevo rol
        new_rol_btn = tk.Button(selection_frame, text="Nuevo Rol de Pagos", 
                               command=self.open_nuevo_rol_window,
                               bg='#2ecc71', fg='white')
        new_rol_btn.pack(side=tk.LEFT, padx=10)
        
        # Cargar empleados
        self.load_empleados()
        
        # Tabla de roles existentes
        table_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        table_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Crear Treeview para roles
        columns = ("ID", "Empleado", "Mes", "Año", "Total Ingresos", "Total Egresos", "Líquido")
        self.roles_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        # Definir columnas
        column_widths = [50, 150, 60, 60, 100, 100, 100]
        for i, col in enumerate(columns):
            self.roles_tree.heading(col, text=col)
            self.roles_tree.column(col, width=column_widths[i], anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.roles_tree.yview)
        self.roles_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.roles_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Bind selección
        self.roles_tree.bind('<<TreeviewSelect>>', self.on_rol_selected)
        
        # Botones para acciones
        action_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        action_frame.pack(pady=10, padx=20, fill=tk.X)
        
        view_btn = tk.Button(action_frame, text="Ver Detalles", command=self.view_rol_details,
                           bg='#3498db', fg='white', width=15)
        view_btn.pack(side=tk.LEFT, padx=5)
        
        edit_btn = tk.Button(action_frame, text="Editar", command=self.edit_rol,
                           bg='#f39c12', fg='white', width=15)
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = tk.Button(action_frame, text="Eliminar", command=self.delete_rol,
                             bg='#e74c3c', fg='white', width=15)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        export_btn = tk.Button(action_frame, text="Exportar PDF", command=self.export_pdf,
                             bg='#9b59b6', fg='white', width=15)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Cargar roles existentes
        self.load_roles()
    
    def load_empleados(self):
        """Cargar lista de empleados activos"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombres, apellidos FROM empleados WHERE activo = 1 ORDER BY apellidos, nombres")
        self.empleados = cursor.fetchall()
        conn.close()
        
        # Llenar combobox
        empleado_options = [f"{emp['apellidos']} {emp['nombres']} (ID: {emp['id']})" for emp in self.empleados]
        self.empleado_combobox['values'] = empleado_options
    
    def on_empleado_selected(self, event):
        """Cuando se selecciona un empleado"""
        selected_index = self.empleado_combobox.current()
        if selected_index >= 0:
            self.current_empleado_id = self.empleados[selected_index]['id']
            self.load_roles()
    
    def load_roles(self):
        """Cargar roles de pagos"""
        # Limpiar tabla
        for item in self.roles_tree.get_children():
            self.roles_tree.delete(item)
        
        # Construir consulta
        query = """
        SELECT rp.id, e.nombres || ' ' || e.apellidos as empleado, 
               rp.mes, rp.año, rp.total_ingresos, rp.total_egresos, rp.liquido_pagar
        FROM rol_pagos rp
        JOIN empleados e ON rp.empleado_id = e.id
        WHERE e.activo = 1
        """
        
        params = []
        
        # Filtrar por empleado si está seleccionado
        if self.current_empleado_id:
            query += " AND rp.empleado_id = ?"
            params.append(self.current_empleado_id)
        
        query += " ORDER BY rp.año DESC, rp.mes DESC, e.apellidos, e.nombres"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        roles = cursor.fetchall()
        conn.close()
        
        # Insertar en la tabla
        for rol in roles:
            self.roles_tree.insert('', tk.END, values=(
                rol['id'],
                rol['empleado'],
                rol['mes'],
                rol['año'],
                f"${rol['total_ingresos']:.2f}",
                f"${rol['total_egresos']:.2f}",
                f"${rol['liquido_pagar']:.2f}"
            ))
    
    def on_rol_selected(self, event):
        """Cuando se selecciona un rol de la tabla"""
        pass  # Puedes implementar funcionalidad adicional aquí
    
    def open_nuevo_rol_window(self):
        """Abrir ventana para crear nuevo rol de pagos"""
        if not self.current_empleado_id and self.empleado_combobox.get():
            # Si hay empleado seleccionado pero no está asignado
            selected_index = self.empleado_combobox.current()
            if selected_index >= 0:
                self.current_empleado_id = self.empleados[selected_index]['id']
        
        NuevoRolWindow(self.root, self, self.current_empleado_id)
    
    def view_rol_details(self):
        """Ver detalles del rol seleccionado"""
        selected = self.roles_tree.focus()
        if not selected:
            messagebox.showinfo("Información", "Seleccione un rol de pagos para ver sus detalles")
            return
        
        values = self.roles_tree.item(selected, 'values')
        if values:
            rol_id = values[0]
            VerRolWindow(self.root, self, rol_id)
    
    def edit_rol(self):
        """Editar rol seleccionado"""
        selected = self.roles_tree.focus()
        if not selected:
            messagebox.showinfo("Información", "Seleccione un rol de pagos para editar")
            return
        
        values = self.roles_tree.item(selected, 'values')
        if values:
            rol_id = values[0]
            EditarRolWindow(self.root, self, rol_id)
    
    def delete_rol(self):
        """Eliminar rol seleccionado"""
        selected = self.roles_tree.focus()
        if not selected:
            messagebox.showinfo("Información", "Seleccione un rol de pagos para eliminar")
            return
        
        values = self.roles_tree.item(selected, 'values')
        if values:
            rol_id = values[0]
            confirm = messagebox.askyesno("Confirmar", 
                                        f"¿Está seguro de que desea eliminar el rol de pagos #{rol_id}?")
            if confirm:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM rol_pagos WHERE id = ?", (rol_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Éxito", "Rol de pagos eliminado correctamente")
                self.load_roles()
    
    def export_pdf(self):
        messagebox.showinfo("Información", "En un sistema real, aquí se generaría un PDF con el rol de pagos")

class NuevoRolWindow:
    def __init__(self, parent, rol_window, empleado_id=None):
        self.parent = parent
        self.rol_window = rol_window
        self.empleado_id = empleado_id
        self.empleado_data = None
        
        # Crear ventana modal
        self.window = tk.Toplevel(parent)
        self.window.title("Nuevo Rol de Pagos")
        self.window.geometry("1200x750")  # Aumentado el ancho para acomodar las dos secciones
        self.window.configure(bg='#f0f0f0')
        self.window.transient(parent)
        self.window.grab_set()
        
        # Frame principal con grid para dividir izquierda y derecha
        main_frame = tk.Frame(self.window, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Configurar grid para mantener la derecha fija
        main_frame.grid_columnconfigure(0, weight=3)  # 75% para formulario
        main_frame.grid_columnconfigure(1, weight=1)  # 25% para sección derecha
        main_frame.grid_rowconfigure(0, weight=1)
        
        # === PARTE IZQUIERDA: FORMULARIO CON SCROLL ===
        left_frame = tk.Frame(main_frame, bg='#f0f0f0')
        left_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        # Canvas y scrollbar para el formulario
        self.canvas = tk.Canvas(left_frame, bg='#f0f0f0', highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollable_frame = tk.Frame(self.canvas, bg='#f0f0f0')
        
        scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas y scrollbar
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Main frame dentro del scrollable
        form_frame = tk.Frame(scrollable_frame, bg='#f0f0f0')
        form_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # === SECCIÓN 1: FECHA Y EMPLEADO ===
        seccion1_frame = tk.LabelFrame(form_frame, text="  Fecha y Empleado  ", 
                                      font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                      padx=10, pady=10)
        seccion1_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Fila 1: Fecha
        fecha_frame = tk.Frame(seccion1_frame, bg='#f0f0f0')
        fecha_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(fecha_frame, text="Fecha del Rol:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold'), width=15).pack(side=tk.LEFT)
        
        # Día
        tk.Label(fecha_frame, text="Día:", bg='#f0f0f0', font=('Arial', 10)).pack(side=tk.LEFT, padx=(20, 5))
        self.dia_var = tk.StringVar(value=str(datetime.now().day).zfill(2))
        dia_cb = ttk.Combobox(fecha_frame, textvariable=self.dia_var, 
                            values=[str(i).zfill(2) for i in range(1, 32)], 
                            state='readonly', width=4, font=('Arial', 10))
        dia_cb.pack(side=tk.LEFT, padx=5)
        
        # Mes
        tk.Label(fecha_frame, text="Mes:", bg='#f0f0f0', font=('Arial', 10)).pack(side=tk.LEFT, padx=(20, 5))
        self.mes_var = tk.StringVar(value=str(datetime.now().month).zfill(2))
        mes_cb = ttk.Combobox(fecha_frame, textvariable=self.mes_var, 
                            values=[str(i).zfill(2) for i in range(1, 13)], 
                            state='readonly', width=4, font=('Arial', 10))
        mes_cb.pack(side=tk.LEFT, padx=5)
        
        # Año
        tk.Label(fecha_frame, text="Año:", bg='#f0f0f0', font=('Arial', 10)).pack(side=tk.LEFT, padx=(20, 5))
        self.ano_var = tk.StringVar(value=str(datetime.now().year))
        ano_cb = ttk.Combobox(fecha_frame, textvariable=self.ano_var, 
                            values=list(range(2020, 2031)), state='readonly', width=6, font=('Arial', 10))
        ano_cb.pack(side=tk.LEFT, padx=5)
        
        #tk.Label(fecha_frame, text="Año:", bg='#f0f0f0', font=('Arial', 10)).pack(side=tk.LEFT, padx=(20, 5))
        #self.año_var = tk.StringVar(value=str(datetime.now().year))  # año_var en lugar de ano_var
        #ano_cb = ttk.Combobox(fecha_frame, textvariable=self.año_var, 
        #            values=list(range(2020, 2031)), state='readonly', width=6, font=('Arial', 10))
        #ano_cb.pack(side=tk.LEFT, padx=5)

        # Fila 2: Empleado
        empleado_frame = tk.Frame(seccion1_frame, bg='#f0f0f0')
        empleado_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(empleado_frame, text="Seleccionar Empleado:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold'), width=18).pack(side=tk.LEFT)
        
        # Cargar empleados
        self.load_empleados()
        empleados_options = self.get_empleados_options()
        
        self.empleado_combobox = ttk.Combobox(empleado_frame, values=empleados_options, 
                                            state="readonly", width=40, font=('Arial', 10),
                                            height=15)
        self.empleado_combobox.pack(side=tk.LEFT, padx=(10, 5))
        self.empleado_combobox.bind('<<ComboboxSelected>>', self.on_empleado_selected)
        
        # Botón para actualizar lista
        refresh_btn = tk.Button(empleado_frame, text="↻ Actualizar", font=('Arial', 9),
                               command=self.actualizar_lista_empleados, bg='#3498db', fg='white')
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Info empleado
        self.info_empleado_frame = tk.Frame(seccion1_frame, bg='#e8f4f8', relief=tk.SUNKEN, bd=2)
        self.info_empleado_frame.pack(fill=tk.X, pady=5)
        
        self.info_empleado_label = tk.Label(self.info_empleado_frame, 
                                          text="• Seleccione un empleado para ver su información", 
                                          bg='#e8f4f8', font=('Arial', 10), fg='#2c3e50')
        self.info_empleado_label.pack(pady=10, padx=10)
        
        # === SECCIÓN 2: DATOS BÁSICOS ===
        seccion2_frame = tk.LabelFrame(form_frame, text="  Datos Básicos  ", 
                                      font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                      padx=10, pady=10)
        seccion2_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Grid para datos básicos
        basic_fields = [
            ("Sueldo Base ($):", "sueldo_entry", 0, 0),
            ("Días Trabajados:", "dias_trabajo_entry", 0, 2),
            ("Bonificación ($):", "bonificacion_entry", 1, 0),
            ("Transporte ($):", "transporte_entry", 1, 2),
            ("Alimentación ($):", "alimentacion_entry", 2, 0),
            ("Horas Extras:", "num_horas_extras_entry", 2, 2),
            ("Otros Ingresos ($):", "otros_ingresos_entry", 3, 0)
        ]
        
        for i in range(4):
            seccion2_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            seccion2_frame.grid_columnconfigure(i, weight=1)
        
        self.entries = {}
        for label, name, row, col in basic_fields:
            lbl = tk.Label(seccion2_frame, text=label, bg='#f0f0f0', font=('Arial', 10))
            lbl.grid(row=row, column=col, sticky='e', padx=10, pady=8)
            
            entry = tk.Entry(seccion2_frame, width=20, font=('Arial', 10))
            entry.grid(row=row, column=col+1, sticky='w', padx=10, pady=8)
            
            if "dias_trabajo" in name:
                entry.insert(0, "30")
            else:
                entry.insert(0, "0.00")
                
            self.entries[name] = entry
        
        # === SECCIÓN 3: CONFIGURACIONES ===
        seccion3_frame = tk.LabelFrame(form_frame, text="  Configuraciones  ", 
                                      font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                      padx=10, pady=10)
        seccion3_frame.pack(fill=tk.X, pady=(0, 15))
        
        config_fields = [
            ("Tipo Horas Extras:", "tipo_horas_combobox", 0, 0, "Ordinarias"),
            ("Décimo 3ro Cobro:", "decimo_tercero_cobro_combobox", 0, 2, "Mensual"),
            ("Décimo 4to Cobro:", "decimo_cuarto_cobro_combobox", 1, 0, "Mensual")
        ]
        
        for i in range(2):
            seccion3_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            seccion3_frame.grid_columnconfigure(i, weight=1)
        
        self.comboboxes = {}
        for label, name, row, col, default in config_fields:
            lbl = tk.Label(seccion3_frame, text=label, bg='#f0f0f0', font=('Arial', 10))
            lbl.grid(row=row, column=col, sticky='e', padx=10, pady=8)
            
            if "tipo_horas" in name:
                values = ["Ordinarias", "Extraordinarias"]
            else:
                values = ["Mensual", "Anual"]
            
            cb = ttk.Combobox(seccion3_frame, values=values, state="readonly", 
                            width=18, font=('Arial', 10))
            cb.set(default)
            cb.grid(row=row, column=col+1, sticky='w', padx=10, pady=8)
            self.comboboxes[name] = cb
        
        # === SECCIÓN 4: DESCUENTOS ===
        seccion4_frame = tk.LabelFrame(form_frame, text="  Descuentos  ", 
                                      font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                      padx=10, pady=10)
        seccion4_frame.pack(fill=tk.X, pady=(0, 15))
        
        descuentos_fields = [
            ("Préstamos IESS ($):", "prestamos_iess_entry", 0, 0),
            ("Impuesto Renta ($):", "impuesto_renta_entry", 0, 2),
            ("Seguro Privado ($):", "seguro_privado_entry", 1, 0),
            ("Comisariato ($):", "comisariato_entry", 1, 2)
        ]
        
        for i in range(2):
            seccion4_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            seccion4_frame.grid_columnconfigure(i, weight=1)
        
        for label, name, row, col in descuentos_fields:
            lbl = tk.Label(seccion4_frame, text=label, bg='#f0f0f0', font=('Arial', 10))
            lbl.grid(row=row, column=col, sticky='e', padx=10, pady=8)
            
            entry = tk.Entry(seccion4_frame, width=20, font=('Arial', 10))
            entry.insert(0, "0.00")
            entry.grid(row=row, column=col+1, sticky='w', padx=10, pady=8)
            self.entries[name] = entry
        
        # === PARTE DERECHA: SECCIONES FIJAS ===
        right_frame = tk.Frame(main_frame, bg='#f0f0f0', width=300)
        right_frame.grid(row=0, column=1, sticky='nsew')
        right_frame.grid_propagate(False)  # Mantener el ancho fijo
        
        # Frame interno para organizar las secciones derechas
        right_inner_frame = tk.Frame(right_frame, bg='#f0f0f0')
        right_inner_frame.pack(fill=tk.BOTH, expand=True)
        
        # === SECCIÓN DERECHA 1: BOTONES (FIJOS) ===
        button_frame = tk.LabelFrame(right_inner_frame, text="  Acciones  ", 
                                   font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                   padx=10, pady=10)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Botones centrados
        btn_style = {'font': ('Arial', 12, 'bold'), 'width': 15, 'height': 2}
        
        calcular_btn = tk.Button(button_frame, text="🧮 CALCULAR", 
                               command=self.calcular_totales, 
                               bg='#3498db', fg='white', **btn_style)
        calcular_btn.pack(pady=10)
        
        guardar_btn = tk.Button(button_frame, text="💾 GUARDAR", 
                              command=self.guardar_rol, 
                              bg='#2ecc71', fg='white', **btn_style)
        guardar_btn.pack(pady=10)
        
        cancelar_btn = tk.Button(button_frame, text="❌ CANCELAR", 
                               command=self.window.destroy, 
                               bg='#e74c3c', fg='white', **btn_style)
        cancelar_btn.pack(pady=10)
        
        # === SECCIÓN DERECHA 2: TABLA DE RESULTADOS (FIJA) ===
        results_frame = tk.LabelFrame(right_inner_frame, text="  Resultados Calculados  ", 
                                    font=('Arial', 12, 'bold'), bg='#f0f0f0', fg='#34495e',
                                    padx=10, pady=10)
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear Treeview para mostrar resultados
        columns = ("concepto", "valor")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="tree headings", height=15)
        
        # Configurar columnas
        self.results_tree.heading("concepto", text="Concepto")
        self.results_tree.heading("valor", text="Valor")
        self.results_tree.column("concepto", width=150, anchor=tk.W)
        self.results_tree.column("valor", width=100, anchor=tk.E)
        
        # Scrollbar para la tabla
        tree_scroll = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=tree_scroll.set)
        
        # Empaquetar treeview y scrollbar
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Datos iniciales de la tabla
        self.resultados_data = {
            'Antigüedad': "0 días",
            'Décimo Cuarto': "$0.00",
            'Décimo Tercero': "$0.00",
            'Fondos Reserva': "$0.00",
            'Valor Horas Extras': "$0.00",
            'Total Ingresos': "$0.00",
            'IESS (9.45%)': "$0.00",
            'Aporte Patronal': "$0.00",
            'Total Egresos': "$0.00",
            'LÍQUIDO A PAGAR': "$0.00"
        }
        
        self.actualizar_tabla_resultados()
        
        # Seleccionar empleado si viene pre-seleccionado
        if self.empleado_id:
            for emp in self.rol_window.empleados:
                if emp['id'] == self.empleado_id:
                    display_text = f"{emp['apellidos']} {emp['nombres']} (ID: {emp['id']})"
                    self.empleado_combobox.set(display_text)
                    self.cargar_datos_empleado(emp['id'])
                    break
        
        # Hacer focus en el combobox de empleado
        self.window.after(100, lambda: self.empleado_combobox.focus())
        
        # Ajustar scrollregion después de que la ventana esté completamente renderizada
        self.window.after(200, self.ajustar_scrollregion)
    
    def actualizar_tabla_resultados(self):
        """Actualizar la tabla de resultados con los valores actuales"""
        # Limpiar tabla existente
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Insertar nuevos datos
        for concepto, valor in self.resultados_data.items():
            # Aplicar formato especial a LÍQUIDO A PAGAR
            tags = ('bold_green',) if concepto == 'LÍQUIDO A PAGAR' else ('bold_blue',) if concepto == 'Antigüedad' else ()
            self.results_tree.insert("", "end", values=(concepto, valor), tags=tags)
        
        # Configurar tags para formato especial
        self.results_tree.tag_configure('bold_green', font=('Arial', 10, 'bold'), foreground='#27ae60')
        self.results_tree.tag_configure('bold_blue', font=('Arial', 10, 'bold'), foreground='#2980b9')
    
    def ajustar_scrollregion(self):
        """Ajustar el scrollregion después de que todo esté renderizado"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def actualizar_lista_empleados(self):
        """Actualizar la lista de empleados"""
        self.load_empleados()
        empleados_options = self.get_empleados_options()
        self.empleado_combobox['values'] = empleados_options
        messagebox.showinfo("Actualizado", "Lista de empleados actualizada")
    
    def load_empleados(self):
        """Cargar lista de empleados"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombres, apellidos, cedula, fecha_ingreso, salario FROM empleados WHERE activo = 1 ORDER BY apellidos, nombres")
        self.empleados = cursor.fetchall()
        conn.close()
    
    def get_empleados_options(self):
        """Obtener opciones para combobox de empleados"""
        return [f"{emp['apellidos']} {emp['nombres']} (ID: {emp['id']})" for emp in self.empleados]
    
    def on_empleado_selected(self, event):
        """Cuando se selecciona un empleado"""
        empleado_text = self.empleado_combobox.get()
        if empleado_text:
            try:
                empleado_id = int(empleado_text.split('(ID: ')[1].replace(')', ''))
                self.cargar_datos_empleado(empleado_id)
            except (IndexError, ValueError):
                messagebox.showerror("Error", "Formato de empleado inválido")
    
    def cargar_datos_empleado(self, empleado_id):
        """Cargar datos del empleado seleccionado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM empleados WHERE id = ?", (empleado_id,))
            self.empleado_data = cursor.fetchone()
            
            if self.empleado_data:
                info_text = (f"• {self.empleado_data['nombres']} {self.empleado_data['apellidos']} | "
                           f"Cédula: {self.empleado_data['cedula']} | "
                           f"Ingreso: {self.empleado_data['fecha_ingreso']} | "
                           f"Salario: ${self.empleado_data['salario']:.2f}")
                self.info_empleado_label.config(text=info_text)
                
                # Auto-completar sueldo base
                self.entries['sueldo_entry'].delete(0, tk.END)
                self.entries['sueldo_entry'].insert(0, str(self.empleado_data['salario']))
                
        except Exception as e:
            print(f"Error cargando datos empleado: {e}")
        finally:
            conn.close()
    
    def calcular_antiguedad(self, fecha_ingreso):
        """Calcular antigüedad del empleado en días"""
        try:
            if not fecha_ingreso:
                return 0
                
            fecha_ing = datetime.strptime(fecha_ingreso, '%Y-%m-%d')
            fecha_rol = datetime(int(self.ano_var.get()), int(self.mes_var.get()), int(self.dia_var.get()))
            #fecha_rol = datetime(int(self.año_var.get()), int(self.mes_var.get()), int(self.dia_var.get()))

            # Calcular diferencia en días
            diferencia = fecha_rol - fecha_ing
            return max(0, diferencia.days)  # No negative days
            
        except ValueError:
            return 0
    
    def calcular_fondos_reserva(self, antiguedad_dias, sueldo_base):
        """Calcular fondos de reserva según antigüedad"""
        # Fondos de reserva se pagan después de 1 año de trabajo (365 días)
        if antiguedad_dias >= 365:
            # 8.33% del sueldo base (1/12 del sueldo anual)
            return round(sueldo_base * 0.0833, 2)
        else:
            return 0.0
    
    def calcular_totales(self):
        """Calcular todos los totales"""
        try:
            if not self.empleado_data:
                messagebox.showwarning("Advertencia", "Seleccione un empleado primero")
                return
            
            # Obtener valores básicos
            sueldo_base = float(self.entries['sueldo_entry'].get() or 0)
            dias_trabajo = float(self.entries['dias_trabajo_entry'].get() or 0)
            bonificacion = float(self.entries['bonificacion_entry'].get() or 0)
            num_horas_extras = float(self.entries['num_horas_extras_entry'].get() or 0)
            tipo_horas = self.comboboxes['tipo_horas_combobox'].get()
            otros_ingresos = float(self.entries['otros_ingresos_entry'].get() or 0)
            
            # Obtener la fecha actual para las condiciones de Décimos
            fecha_actual = datetime.now()
            dia_actual = fecha_actual.day
            mes_actual = fecha_actual.month
            
            # Calcular antigüedad
            fecha_ingreso = self.empleado_data['fecha_ingreso']
            antiguedad_dias = self.calcular_antiguedad(fecha_ingreso)
            
            # Mostrar antigüedad
            antiguedad_anos = antiguedad_dias // 365
            antiguedad_meses = (antiguedad_dias % 365) // 30
            antiguedad_dias_resto = antiguedad_dias % 30
            
            antiguedad_str = f"{antiguedad_anos}a {antiguedad_meses}m {antiguedad_dias_resto}d"
            self.resultados_data['Antigüedad'] = antiguedad_str
            
            # 1. Cálculo de Horas Trabajadas (8 horas por día)
            horas_trabajadas = dias_trabajo * 8
            # Podrías agregar esto a la tabla de resultados si lo necesitas
            
            # 2. Cálculo de Horas Extras
            salario_hora = sueldo_base / 240 if sueldo_base > 0 else 0.0
            horas_extras_valor = 0.0
            
            if num_horas_extras > 0:
                if tipo_horas == "Ordinarias":
                    horas_extras_valor = round(num_horas_extras * salario_hora * 1.5, 2)
                elif tipo_horas == "Extraordinarias":
                    horas_extras_valor = round(num_horas_extras * salario_hora * 2.0, 2)
            
            self.resultados_data['Valor Horas Extras'] = f"${horas_extras_valor:.2f}"
            
            # 3. Cálculo del Décimo Cuarto Sueldo
            decimo_cuarto_cobro = self.comboboxes['decimo_cuarto_cobro_combobox'].get()
            decimo_cuarto = 0.0
            
            if decimo_cuarto_cobro == "Mensual":
                decimo_cuarto = round(470 / 12, 2)  # SBU 2024 = $470
            else: # Cobro Anual
                # La fecha límite para el cobro anual en la Sierra/Amazonía es el 15 de agosto.
                if (mes_actual == 8 and dia_actual <= 15):
                    decimo_cuarto = 0.0
                else:
                    # Para cálculo anual completo
                    decimo_cuarto = 470.0  # SBU completo
            
            self.resultados_data['Décimo Cuarto'] = f"${decimo_cuarto:.2f}"
            
            # 4. Cálculo del Décimo Tercer Sueldo
            decimo_tercero_cobro = self.comboboxes['decimo_tercero_cobro_combobox'].get()
            decimo_tercero = 0.0
            base_decimo_tercero = sueldo_base + horas_extras_valor + bonificacion
            
            if decimo_tercero_cobro == "Mensual":
                decimo_tercero = round(base_decimo_tercero / 12, 2)
            else: # Cobro Anual
                # La fecha límite para el cobro anual es el 23 de diciembre.
                if (mes_actual == 12 and dia_actual <= 23):
                    decimo_tercero = 0.0
                else:
                    decimo_tercero = base_decimo_tercero  # Sueldo completo anual
            
            self.resultados_data['Décimo Tercero'] = f"${decimo_tercero:.2f}"
            
            # 5. Cálculo de Fondos de Reserva (considerando antigüedad)
            fondos_reserva = self.calcular_fondos_reserva(antiguedad_dias, sueldo_base)
            self.resultados_data['Fondos Reserva'] = f"${fondos_reserva:.2f}"
            
            # 6. Cálculo de IESS (9.45%)
            base_iess = sueldo_base + bonificacion + horas_extras_valor
            iess = round(base_iess * 0.0945, 2)
            self.resultados_data['IESS (9.45%)'] = f"${iess:.2f}"
            
            # 7. Aporte Patronal (11.15%)
            aporte_patronal = round(sueldo_base * 0.1115, 2)
            self.resultados_data['Aporte Patronal'] = f"${aporte_patronal:.2f}"
            
            # 8. Otros valores
            transporte = float(self.entries['transporte_entry'].get() or 0)
            alimentacion = float(self.entries['alimentacion_entry'].get() or 0)
            prestamos_iess = float(self.entries['prestamos_iess_entry'].get() or 0)
            impuesto_renta = float(self.entries['impuesto_renta_entry'].get() or 0)
            seguro_privado = float(self.entries['seguro_privado_entry'].get() or 0)
            comisariato = float(self.entries['comisariato_entry'].get() or 0)
            
            # 9. Total Ingresos
            total_ingresos = (sueldo_base + transporte + alimentacion + decimo_cuarto + 
                             decimo_tercero + fondos_reserva + horas_extras_valor + otros_ingresos)
            self.resultados_data['Total Ingresos'] = f"${total_ingresos:.2f}"
            
            # 10. Total Egresos
            total_egresos = iess + prestamos_iess + impuesto_renta + seguro_privado + comisariato
            self.resultados_data['Total Egresos'] = f"${total_egresos:.2f}"
            
            # 11. Líquido a Pagar
            liquido_pagar = total_ingresos - total_egresos
            self.resultados_data['LÍQUIDO A PAGAR'] = f"${liquido_pagar:.2f}"
            
            # Actualizar la tabla de resultados
            self.actualizar_tabla_resultados()
            
        except ValueError:
            messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos")
        except Exception as e:
            messagebox.showerror("Error", f"Error en cálculo: {str(e)}")
    
    def guardar_rol(self):
        """Guardar nuevo rol de pagos"""
        try:
            # Validaciones
            if not self.empleado_data:
                messagebox.showerror("Error", "Seleccione un empleado")
                return
            
            empleado_id = self.empleado_data['id']
            
            # Validar fecha
            dia = int(self.dia_var.get() or 0)
            mes = int(self.mes_var.get() or 0)
            ano = int(self.ano_var.get() or 0)
            #año = int(self.año_var.get() or 0)  # año en lugar de ano
            
            if not (1 <= dia <= 31):
                messagebox.showerror("Error", "Día debe estar entre 1 y 31")
                return
            if not (1 <= mes <= 12):
                messagebox.showerror("Error", "Mes debe estar entre 1 y 12")
                return
            
            # Obtener valores
            valores = {
                'sueldo': float(self.entries['sueldo_entry'].get() or 0),
                'dias_trabajo': float(self.entries['dias_trabajo_entry'].get() or 0),
                'bonificacion': float(self.entries['bonificacion_entry'].get() or 0),
                'transporte': float(self.entries['transporte_entry'].get() or 0),
                'alimentacion': float(self.entries['alimentacion_entry'].get() or 0),
                'num_horas_extras': float(self.entries['num_horas_extras_entry'].get() or 0),
                'tipo_horas': self.comboboxes['tipo_horas_combobox'].get(),
                'decimo_tercero_cobro': self.comboboxes['decimo_tercero_cobro_combobox'].get(),
                'decimo_cuarto_cobro': self.comboboxes['decimo_cuarto_cobro_combobox'].get(),
                'otros_ingresos': float(self.entries['otros_ingresos_entry'].get() or 0),
                'prestamos_iess': float(self.entries['prestamos_iess_entry'].get() or 0),
                'impuesto_renta': float(self.entries['impuesto_renta_entry'].get() or 0),
                'seguro_privado': float(self.entries['seguro_privado_entry'].get() or 0),
                'comisariato': float(self.entries['comisariato_entry'].get() or 0)
            }
            
            # Obtener valores calculados de la tabla
            decimo_cuarto = float(self.resultados_data['Décimo Cuarto'].replace('$', ''))
            decimo_tercero = float(self.resultados_data['Décimo Tercero'].replace('$', ''))
            fondos_reserva = float(self.resultados_data['Fondos Reserva'].replace('$', ''))
            valor_horas_extras = float(self.resultados_data['Valor Horas Extras'].replace('$', ''))
            total_ingresos = float(self.resultados_data['Total Ingresos'].replace('$', ''))
            iess = float(self.resultados_data['IESS (9.45%)'].replace('$', ''))
            aporte_patronal = float(self.resultados_data['Aporte Patronal'].replace('$', ''))
            total_egresos = float(self.resultados_data['Total Egresos'].replace('$', ''))
            liquido_pagar = float(self.resultados_data['LÍQUIDO A PAGAR'].replace('$', ''))
            
            # DEBUG: Mostrar información de diagnóstico
            print(f"Intentando insertar: dia={dia}, mes={mes}, año={ano}")
            print(f"Empleado ID: {empleado_id}")
            
            # DEBUG: Verificar estructura de la tabla
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(rol_pagos)")
            columnas = cursor.fetchall()
            print("Columnas de la tabla rol_pagos:")
            for col in columnas:
                print(f"  {col[1]} ({col[2]})")
            conn.close()

            # Guardar en base de datos
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO rol_pagos 
                (empleado_id, dia, mes, año, sueldo, dias_trabajo, bonificacion, transporte, alimentacion,
                horas_extras, tipo_horas_extras, valor_horas_extras, decimo_tercero, decimo_cuarto,
                fondos_reserva, otros_ingresos, iess, prestamos_iess, impuesto_renta, seguro_privado,
                comisariato, aporte_patronal, total_ingresos, total_egresos, liquido_pagar)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                empleado_id, dia, mes, ano, valores['sueldo'], valores['dias_trabajo'], 
                valores['bonificacion'], valores['transporte'], valores['alimentacion'],
                valores['num_horas_extras'], valores['tipo_horas'], valor_horas_extras,
                decimo_tercero, decimo_cuarto, fondos_reserva, valores['otros_ingresos'],
                iess, valores['prestamos_iess'], valores['impuesto_renta'], 
                valores['seguro_privado'], valores['comisariato'], aporte_patronal,
                total_ingresos, total_egresos, liquido_pagar
            ))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", "Rol de pagos guardado correctamente")
            self.window.destroy()
            self.rol_window.load_roles()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar rol de pagos: {str(e)}")

class VerRolWindow:
    def __init__(self, parent, rol_window, rol_id):
        self.parent = parent
        self.rol_window = rol_window
        self.rol_id = rol_id
        
        # Crear ventana modal
        self.window = tk.Toplevel(parent)
        self.window.title("Detalles del Rol de Pagos")
        self.window.geometry("500x600")
        self.window.configure(bg='#f0f0f0')
        self.window.transient(parent)
        self.window.grab_set()
        
        # Cargar datos del rol
        self.rol_data = self.load_rol_data()
        if not self.rol_data:
            self.window.destroy()
            return
        
        # Frame principal
        main_frame = tk.Frame(self.window, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(main_frame, text="Detalles del Rol de Pagos", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Información del empleado y período
        info_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        info_frame.pack(pady=5, fill=tk.X, padx=10)
        
        info_text = f"Empleado: {self.rol_data['empleado']}\nPeríodo: {self.rol_data['mes']}/{self.rol_data['año']}"
        tk.Label(info_frame, text=info_text, bg='white', font=('Arial', 12)).pack(pady=10)
        
        # Frame de detalles
        details_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        details_frame.pack(pady=10, fill=tk.BOTH, expand=True, padx=10)
        
        # Crear Treeview para mostrar detalles
        columns = ("Concepto", "Valor")
        tree = ttk.Treeview(details_frame, columns=columns, show='headings', height=20)
        
        # Definir columnas
        tree.heading("Concepto", text="Concepto")
        tree.heading("Valor", text="Valor")
        tree.column("Concepto", width=250, anchor=tk.W)
        tree.column("Valor", width=150, anchor=tk.E)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Insertar datos de ingresos
        tree.insert('', tk.END, values=("INGRESOS", ""))
        tree.insert('', tk.END, values=("  Sueldo Base", f"${self.rol_data['sueldo']:.2f}"))
        tree.insert('', tk.END, values=("  Bonificación/Comisión", f"${self.rol_data['bonificacion']:.2f}"))
        tree.insert('', tk.END, values=("  Transporte", f"${self.rol_data['transporte']:.2f}"))
        tree.insert('', tk.END, values=("  Alimentación", f"${self.rol_data['alimentacion']:.2f}"))
        tree.insert('', tk.END, values=("  Décimo Tercero", f"${self.rol_data['decimo_tercero']:.2f}"))
        tree.insert('', tk.END, values=("  Décimo Cuarto", f"${self.rol_data['decimo_cuarto']:.2f}"))
        tree.insert('', tk.END, values=("  Fondos de Reserva", f"${self.rol_data['fondos_reserva']:.2f}"))
        tree.insert('', tk.END, values=("  Vacaciones", f"${self.rol_data['vacaciones']:.2f}"))
        tree.insert('', tk.END, values=("  Horas Extras", f"${self.rol_data['valor_horas_extras']:.2f}"))
        tree.insert('', tk.END, values=("  Total Ingresos", f"${self.rol_data['total_ingresos']:.2f}"))
        
        # Separador
        tree.insert('', tk.END, values=("", ""))
        
        # Insertar datos de egresos
        tree.insert('', tk.END, values=("EGRESOS", ""))
        tree.insert('', tk.END, values=("  IESS", f"${self.rol_data['iess']:.2f}"))
        tree.insert('', tk.END, values=("  Préstamos", f"${self.rol_data['prestamos']:.2f}"))
        tree.insert('', tk.END, values=("  Impuesto a la Renta", f"${self.rol_data['impuesto_renta']:.2f}"))
        tree.insert('', tk.END, values=("  Seguro Privado", f"${self.rol_data['seguro_privado']:.2f}"))
        tree.insert('', tk.END, values=("  Comisariato", f"${self.rol_data['comisariato']:.2f}"))
        tree.insert('', tk.END, values=("  Total Egresos", f"${self.rol_data['total_egresos']:.2f}"))
        
        # Separador
        tree.insert('', tk.END, values=("", ""))
        
        # Insertar líquido a pagar
        tree.insert('', tk.END, values=("LÍQUIDO A PAGAR", f"${self.rol_data['liquido_pagar']:.2f}"))
        
        # Botones
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        export_btn = tk.Button(button_frame, text="Exportar PDF", command=self.export_pdf,
                             bg='#9b59b6', fg='white', width=15)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        cerrar_btn = tk.Button(button_frame, text="Cerrar", command=self.window.destroy,
                             bg='#95a5a6', fg='white', width=15)
        cerrar_btn.pack(side=tk.LEFT, padx=5)
    
    def load_rol_data(self):
        """Cargar datos del rol desde la base de datos"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT rp.*, e.nombres || ' ' || e.apellidos as empleado
                FROM rol_pagos rp
                JOIN empleados e ON rp.empleado_id = e.id
                WHERE rp.id = ?
            """, (self.rol_id,))
            
            rol_data = cursor.fetchone()
            if not rol_data:
                messagebox.showerror("Error", "No se encontró el rol de pagos")
                return None
            
            return dict(rol_data)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
            return None
        finally:
            conn.close()
    
    def export_pdf(self):
        """Exportar a PDF"""
        messagebox.showinfo("Exportar", "Funcionalidad de exportación PDF será implementada")

class EditarRolWindow:
    def __init__(self, parent, rol_window, rol_id):
        self.parent = parent
        self.rol_window = rol_window
        self.rol_id = rol_id
        
        # Cargar datos del rol
        self.rol_data = self.load_rol_data()
        if not self.rol_data:
            return
        
        # Crear ventana modal
        self.window = tk.Toplevel(parent)
        self.window.title("Editar Rol de Pagos")
        self.window.geometry("600x700")
        self.window.configure(bg='#f0f0f0')
        self.window.transient(parent)
        self.window.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(self.window, bg='#f0f0f0')
        main_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        # Título
        title_label = tk.Label(main_frame, text="Editar Rol de Pagos", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Información del empleado y período (solo lectura)
        info_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        info_frame.pack(pady=5, fill=tk.X, padx=10)
        
        info_text = f"Empleado: {self.rol_data['empleado']} | Período: {self.rol_data['mes']}/{self.rol_data['año']}"
        tk.Label(info_frame, text=info_text, bg='white', font=('Arial', 11)).pack(pady=8)
        
        # Formulario
        form_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=1)
        form_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Campos editables del formulario
        fields = [
            ("Sueldo Base:", "sueldo_entry"),
            ("Bonificación:", "bonificacion_entry"),
            ("Transporte:", "transporte_entry"),
            ("Alimentación:", "alimentacion_entry"),
            ("Horas Extras:", "horas_extras_entry"),
            ("Valor por Hora Extra:", "valor_hora_entry"),
            ("Décimo Tercero:", "decimo_tercero_entry"),
            ("Décimo Cuarto:", "decimo_cuarto_entry"),
            ("Fondos de Reserva:", "fondos_reserva_entry"),
            ("Vacaciones:", "vacaciones_entry"),
            ("IESS (%):", "iess_entry"),
            ("Préstamos:", "prestamos_entry"),
            ("Impuesto a la Renta:", "impuesto_renta_entry"),
            ("Seguro Privado:", "seguro_privado_entry"),
            ("Comisariato:", "comisariato_entry")
        ]
        
        self.entries = {}
        
        for i, (label, name) in enumerate(fields):
            row_frame = tk.Frame(form_frame, bg='white')
            row_frame.pack(fill=tk.X, pady=3, padx=10)
            
            tk.Label(row_frame, text=label, bg='white', width=20, anchor='e').pack(side=tk.LEFT, padx=5)
            
            # Valor por defecto basado en datos existentes
            default_value = str(self.rol_data[name.replace('_entry', '')])
            
            if name == "iess_entry":
                # Calcular porcentaje de IESS
                iess_percent = (self.rol_data['iess'] / self.rol_data['sueldo'] * 100) if self.rol_data['sueldo'] > 0 else 9.45
                default_value = f"{iess_percent:.2f}"
            
            entry = tk.Entry(row_frame, width=30)
            entry.insert(0, default_value)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            
            self.entries[name] = entry
        
        # Botones
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        calcular_btn = tk.Button(button_frame, text="Calcular Totales", command=self.calcular_totales,
                               bg='#3498db', fg='white', width=15)
        calcular_btn.pack(side=tk.LEFT, padx=5)
        
        guardar_btn = tk.Button(button_frame, text="Guardar Cambios", command=self.guardar_cambios,
                              bg='#2ecc71', fg='white', width=15)
        guardar_btn.pack(side=tk.LEFT, padx=5)
        
        cancelar_btn = tk.Button(button_frame, text="Cancelar", command=self.window.destroy,
                               bg='#95a5a6', fg='white', width=15)
        cancelar_btn.pack(side=tk.LEFT, padx=5)
    
    def load_rol_data(self):
        """Cargar datos del rol desde la base de datos"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT rp.*, e.nombres || ' ' || e.apellidos as empleado
                FROM rol_pagos rp
                JOIN empleados e ON rp.empleado_id = e.id
                WHERE rp.id = ?
            """, (self.rol_id,))
            
            rol_data = cursor.fetchone()
            if not rol_data:
                messagebox.showerror("Error", "No se encontró el rol de pagos")
                return None
            
            return dict(rol_data)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
            return None
        finally:
            conn.close()
    
    def calcular_totales(self):
        """Calcular totales automáticamente"""
        try:
            # Obtener valores
            sueldo = float(self.entries['sueldo_entry'].get() or 0)
            bonificacion = float(self.entries['bonificacion_entry'].get() or 0)
            transporte = float(self.entries['transporte_entry'].get() or 0)
            alimentacion = float(self.entries['alimentacion_entry'].get() or 0)
            horas_extras = float(self.entries['horas_extras_entry'].get() or 0)
            valor_hora = float(self.entries['valor_hora_entry'].get() or 0)
            
            # Calcular ingresos
            valor_horas_extras = horas_extras * valor_hora
            total_ingresos = (sueldo + bonificacion + transporte + alimentacion + 
                             float(self.entries['decimo_tercero_entry'].get() or 0) +
                             float(self.entries['decimo_cuarto_entry'].get() or 0) +
                             float(self.entries['fondos_reserva_entry'].get() or 0) +
                             float(self.entries['vacaciones_entry'].get() or 0) +
                             valor_horas_extras)
            
            # Calcular egresos
            iess_porcentaje = float(self.entries['iess_entry'].get() or 0)
            iess = sueldo * (iess_porcentaje / 100)
            prestamos = float(self.entries['prestamos_entry'].get() or 0)
            impuesto_renta = float(self.entries['impuesto_renta_entry'].get() or 0)
            seguro_privado = float(self.entries['seguro_privado_entry'].get() or 0)
            comisariato = float(self.entries['comisariato_entry'].get() or 0)
            
            total_egresos = iess + prestamos + impuesto_renta + seguro_privado + comisariato
            
            # Calcular líquido a pagar
            liquido_pagar = total_ingresos - total_egresos
            
            # Mostrar resultados
            messagebox.showinfo("Totales Calculados", 
                              f"Total Ingresos: ${total_ingresos:.2f}\n"
                              f"Total Egresos: ${total_egresos:.2f}\n"
                              f"Líquido a Pagar: ${liquido_pagar:.2f}")
            
        except ValueError:
            messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos")
    
    def guardar_cambios(self):
        """Guardar cambios en el rol de pagos"""
        try:
            # Obtener todos los valores
            valores = {}
            for key, entry in self.entries.items():
                field_name = key.replace('_entry', '')
                valores[field_name] = float(entry.get() or 0)
            
            # Calcular totales
            valor_horas_extras = valores['horas_extras'] * valores['valor_hora']
            
            total_ingresos = (valores['sueldo'] + valores['bonificacion'] + 
                             valores['transporte'] + valores['alimentacion'] + 
                             valores['decimo_tercero'] + valores['decimo_cuarto'] + 
                             valores['fondos_reserva'] + valores['vacaciones'] + 
                             valor_horas_extras)
            
            iess = valores['sueldo'] * (valores['iess'] / 100)
            total_egresos = (iess + valores['prestamos'] + valores['impuesto_renta'] + 
                            valores['seguro_privado'] + valores['comisariato'])
            
            liquido_pagar = total_ingresos - total_egresos
            
            # Actualizar en base de datos
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE rol_pagos SET
                sueldo = ?, bonificacion = ?, transporte = ?, alimentacion = ?,
                decimo_tercero = ?, decimo_cuarto = ?, fondos_reserva = ?, vacaciones = ?,
                horas_extras = ?, valor_horas_extras = ?, iess = ?, prestamos = ?,
                impuesto_renta = ?, seguro_privado = ?, comisariato = ?,
                total_ingresos = ?, total_egresos = ?, liquido_pagar = ?
                WHERE id = ?
            """, (
                valores['sueldo'], valores['bonificacion'], valores['transporte'], 
                valores['alimentacion'], valores['decimo_tercero'], valores['decimo_cuarto'],
                valores['fondos_reserva'], valores['vacaciones'], valores['horas_extras'],
                valor_horas_extras, iess, valores['prestamos'], valores['impuesto_renta'],
                valores['seguro_privado'], valores['comisariato'], total_ingresos,
                total_egresos, liquido_pagar, self.rol_id
            ))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", "Rol de pagos actualizado correctamente")
            self.window.destroy()
            self.rol_window.load_roles()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar rol de pagos: {str(e)}")