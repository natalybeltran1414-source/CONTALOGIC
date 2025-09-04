import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection

class ContabilidadWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        
        # Frame principal
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Título
        title_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="Contabilidad General", 
                font=('Arial', 18, 'bold'), bg='#f0f0f0').pack()
        
        # Filtros por mes y año
        filter_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        filter_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(filter_frame, text="Mes:", bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        self.mes_combobox = ttk.Combobox(filter_frame, values=list(range(1, 13)), width=5, state="readonly")
        self.mes_combobox.pack(side=tk.LEFT, padx=5)
        self.mes_combobox.set("")  # Todos los meses por defecto
        
        tk.Label(filter_frame, text="Año:", bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        self.ano_combobox = ttk.Combobox(filter_frame, values=list(range(2020, 2031)), width=5, state="readonly")
        self.ano_combobox.pack(side=tk.LEFT, padx=5)
        self.ano_combobox.set("")  # Todos los años por defecto
        
        filter_btn = tk.Button(filter_frame, text="Filtrar", command=self.load_data, 
                              bg='#3498db', fg='white')
        filter_btn.pack(side=tk.LEFT, padx=10)
        
        export_btn = tk.Button(filter_frame, text="Exportar PDF", command=self.export_pdf, 
                              bg='#2ecc71', fg='white')
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Tabla de contabilidad
        table_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        table_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Crear Treeview
        columns = ("Cédula", "Nombre", "Cargo", "Total Ingresos", "Total Egresos", "Líquido a Pagar")
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Definir columnas
        column_widths = [100, 200, 150, 120, 120, 120]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths[i], anchor=tk.E if i > 2 else tk.W)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Frame para totales
        self.totals_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.totals_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Cargar datos iniciales
        self.load_data()
    
    def load_data(self):
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Limpiar frame de totales
        for widget in self.totals_frame.winfo_children():
            widget.destroy()
        
        # Obtener filtros
        mes = self.mes_combobox.get()
        ano = self.ano_combobox.get()
        
        # Construir consulta
        query = """
        SELECT e.cedula, e.nombres || ' ' || e.apellidos as nombre, e.cargo,
               SUM(r.total_ingresos) as total_ingresos,
               SUM(r.total_egresos) as total_egresos,
               SUM(r.liquido_pagar) as liquido_pagar
        FROM empleados e
        JOIN rol_pagos r ON e.id = r.empleado_id
        WHERE e.activo = 1
        """
        
        params = []
        
        if mes:
            query += " AND r.mes = ?"
            params.append(int(mes))
        
        if ano:
            query += " AND r.año = ?"
            params.append(int(ano))
        
        query += " GROUP BY e.id ORDER BY e.apellidos, e.nombres"
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Variables para totales generales
        total_ingresos_general = 0
        total_egresos_general = 0
        total_liquido_general = 0
        
        # Insertar datos en la tabla
        for row in rows:
            self.tree.insert('', tk.END, values=(
                row['cedula'], row['nombre'], row['cargo'],
                f"${row['total_ingresos']:.2f}" if row['total_ingresos'] else "$0.00",
                f"${row['total_egresos']:.2f}" if row['total_egresos'] else "$0.00",
                f"${row['liquido_pagar']:.2f}" if row['liquido_pagar'] else "$0.00"
            ))
            
            # Sumar a totales generales
            total_ingresos_general += row['total_ingresos'] or 0
            total_egresos_general += row['total_egresos'] or 0
            total_liquido_general += row['liquido_pagar'] or 0
        
        conn.close()
        
        # Mostrar totales generales
        totals_text = f"TOTAL GENERAL: Ingresos: ${total_ingresos_general:.2f} | Egresos: ${total_egresos_general:.2f} | Liquido a Pagar: ${total_liquido_general:.2f}"
        tk.Label(self.totals_frame, text=totals_text, bg='#f0f0f0', 
                font=('Arial', 12, 'bold')).pack()
    
    def export_pdf(self):
        messagebox.showinfo("Información", "En un sistema real, aquí se generaría un PDF con el reporte de contabilidad")
        # Esta funcionalidad requeriría una librería como ReportLab o WeasyPrint