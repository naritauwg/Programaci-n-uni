import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class Producto:
    """Representa un artículo individual dentro del inventario."""
    def __init__(self, id_producto, nombre, categoria, cantidad, precio):
        self.id_producto = id_producto
        self.nombre = nombre
        self.categoria = categoria
        self.cantidad = cantidad
        self.precio = precio

    def a_diccionario(self):
        return {
            "id_producto": self.id_producto,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "cantidad": self.cantidad,
            "precio": self.precio
        }

class GestorInventario:
    def __init__(self, archivo_datos="inventario.json"):
        self.archivo_datos = archivo_datos
        self.productos = {}
        self.cargar_datos()

    def cargar_datos(self):
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    for pid, info in datos.items():
                        self.productos[pid] = Producto(**info)
            except:
                self.productos = {}

    def guardar_datos(self):
        datos_serializados = {pid: prod.a_diccionario() for pid, prod in self.productos.items()}
        with open(self.archivo_datos, 'w', encoding='utf-8') as f:
            json.dump(datos_serializados, f, indent=4, ensure_ascii=False)

class InventarioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("StockMaster Pro - Gestión de Inventario")
        self.root.geometry("980x700")
        self.root.minsize(900, 650)
        self.root.resizable(True, True)
        self.root.configure(bg="#edf2f7")
        self.root.option_add("*Font", ("Inter", 10))
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.gestor = GestorInventario()
        self.modo_oscuro_var = tk.BooleanVar(value=False)
        self.modo_oscuro = False
        self.stock_cantidad_var = tk.StringVar()

        # Estilos modernos para la interfaz
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=28, font=("Inter", 10))
        self.style.configure("Treeview.Heading", font=("Inter", 10, "bold"))
        self.style.configure("TButton", font=("Inter", 10), padding=6)
        self.style.configure("Accent.TButton", foreground="white", background="#4f46e5")
        self.style.map("Accent.TButton", background=[("active", "#4338ca")])
        self.style.configure("Danger.TButton", foreground="white", background="#ef4444")
        self.style.map("Danger.TButton", background=[("active", "#dc2626")])
        self.style.configure("TEntry", fieldbackground="#ffffff", foreground="#0f172a")
        
        self.crear_widgets()
        self.aplicar_tema()
        self.actualizar_tabla()

    def crear_widgets(self):
        self.crear_menu()

        header_frame = tk.Frame(self.root, bg="#4f46e5", height=90)
        header_frame.pack(fill="x", side="top")
        
        tk.Label(header_frame, text="StockMaster Pro", font=("Inter", 20, "bold"),
                 bg="#4f46e5", fg="white").pack(pady=24, padx=30, side="left")
        tk.Label(header_frame, text="Interfaz en modo ventana para gestionar tu inventario", font=("Inter", 10),
                 bg="#4f46e5", fg="#dbeafe").pack(pady=24, padx=(0, 30), side="left")

        main_container = tk.Frame(self.root, bg="#edf2f7", padx=20, pady=20)
        main_container.pack(fill="both", expand=True)
        main_container.columnconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=2)
        main_container.rowconfigure(0, weight=1)

        form_frame = tk.LabelFrame(main_container, text="Registro de Producto", font=("Inter", 10, "bold"),
                                  bg="white", padx=18, pady=18, relief="flat", borderwidth=1)
        form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=0)
        form_frame.columnconfigure(1, weight=1)

        labels = ["ID Único:", "Nombre:", "Categoría:", "Cantidad:", "Precio ($):"]
        self.entries = {}
        
        for i, label in enumerate(labels):
            tk.Label(form_frame, text=label, bg="white", font=("Inter", 10)).grid(row=i, column=0, sticky="w", pady=8)
            entry = ttk.Entry(form_frame)
            entry.grid(row=i, column=1, sticky="ew", pady=8, padx=(10, 0))
            self.entries[label] = entry

        btn_add = ttk.Button(form_frame, text="Guardar Producto", style="Accent.TButton", command=self.agregar_producto)
        btn_add.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(15, 0))

        table_panel = tk.Frame(main_container, bg="#edf2f7")
        table_panel.grid(row=0, column=1, sticky="nsew")
        table_panel.rowconfigure(1, weight=1)

        search_frame = tk.Frame(table_panel, bg="#edf2f7")
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        search_frame.columnconfigure(1, weight=1)

        tk.Label(search_frame, text="Buscar:", bg="#edf2f7").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        search_entry.bind("<Return>", lambda event: self.buscar_producto())

        ttk.Button(search_frame, text="Buscar", style="Accent.TButton", command=self.buscar_producto).grid(row=0, column=2, padx=(0, 8))
        ttk.Button(search_frame, text="Mostrar todo", command=lambda: [self.search_var.set(""), self.actualizar_tabla()]).grid(row=0, column=3)

        table_frame = tk.Frame(table_panel, bg="white", bd=1, relief="solid")
        table_frame.grid(row=1, column=0, sticky="nsew")

        columns = ("ID", "Nombre", "Categoría", "Cantidad", "Precio")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        self.tree.tag_configure("sin_stock", background="#fee2e2", foreground="#b91c1c")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        toolbar_frame = tk.Frame(self.root, bg="#edf2f7", padx=20)
        toolbar_frame.pack(fill="x", pady=(0, 15))

        btn_del = ttk.Button(toolbar_frame, text="Eliminar Producto Seleccionado", style="Danger.TButton", command=self.eliminar_producto)
        btn_del.pack(side="left", pady=4)

        tk.Label(toolbar_frame, text="Ajustar stock:", bg="#edf2f7").pack(side="left", padx=(24, 8))
        stock_entry = ttk.Entry(toolbar_frame, textvariable=self.stock_cantidad_var, width=10)
        stock_entry.pack(side="left", padx=(0, 10), pady=4)
        stock_entry.insert(0, "1")

        ttk.Button(toolbar_frame, text="Sumar stock", style="Accent.TButton", command=lambda: self.ajustar_stock(1)).pack(side="left", padx=(0, 8), pady=4)
        ttk.Button(toolbar_frame, text="Restar stock", style="Danger.TButton", command=lambda: self.ajustar_stock(-1)).pack(side="left", pady=4)

    def crear_menu(self):
        menubar = tk.Menu(self.root)
        archivo_menu = tk.Menu(menubar, tearoff=0)
        archivo_menu.add_command(label="Salir", command=self.root.quit)
        menubar.add_cascade(label="Archivo", menu=archivo_menu)

        ayuda_menu = tk.Menu(menubar, tearoff=0)
        ayuda_menu.add_command(label="Acerca de", command=lambda: messagebox.showinfo("Acerca de", "StockMaster Pro\nInterfaz modo ventana para inventario."))
        menubar.add_cascade(label="Ayuda", menu=ayuda_menu)

        ver_menu = tk.Menu(menubar, tearoff=0)
        ver_menu.add_checkbutton(label="Modo oscuro", variable=self.modo_oscuro_var, command=self.toggle_modo_oscuro)
        menubar.add_cascade(label="Ver", menu=ver_menu)

        self.root.config(menu=menubar)

    def buscar_producto(self):
        termino = self.search_var.get().strip().lower()
        self.actualizar_tabla(termino)

    def toggle_modo_oscuro(self):
        self.modo_oscuro = self.modo_oscuro_var.get()
        self.aplicar_tema()

    def aplicar_tema(self):
        if self.modo_oscuro:
            colores = {
                "fondo": "#0f172a",
                "fondo_secundario": "#111827",
                "panel": "#111827",
                "texto": "#e2e8f0",
                "texto_secundario": "#cbd5e1",
                "bordes": "#334155",
                "entrada": "#1e293b",
                "tabla": "#0f172a",
                "encabezado": "#1e293b"
            }
        else:
            colores = {
                "fondo": "#edf2f7",
                "fondo_secundario": "#ffffff",
                "panel": "#edf2f7",
                "texto": "#0f172a",
                "texto_secundario": "#475569",
                "bordes": "#cbd5e1",
                "entrada": "#ffffff",
                "tabla": "#ffffff",
                "encabezado": "#f8fafc"
            }

        self.root.configure(bg=colores["fondo"])

        for widget in self.root.winfo_children():
            self._aplicar_colores_recursivo(widget, colores)

        self.style.configure("Treeview", background=colores["tabla"], fieldbackground=colores["tabla"], foreground=colores["texto"], rowheight=28)
        self.style.configure("Treeview.Heading", background=colores["encabezado"], foreground=colores["texto"], font=("Inter", 10, "bold"))
        self.style.configure("TEntry", fieldbackground=colores["entrada"], foreground=colores["texto"])
        self.style.configure("TButton", foreground=colores["texto"], background="#4f46e5")
        self.style.configure("Accent.TButton", foreground="white", background="#2563eb")
        self.style.map("Accent.TButton", background=[("active", "#1d4ed8")])
        self.style.configure("Danger.TButton", foreground="white", background="#dc2626")
        self.style.map("Danger.TButton", background=[("active", "#b91c1c")])

    def _aplicar_colores_recursivo(self, widget, colores):
        config = {}
        if isinstance(widget, tk.Frame) or isinstance(widget, tk.LabelFrame):
            config["bg"] = colores["panel"] if isinstance(widget, tk.LabelFrame) else colores["fondo"]
        elif isinstance(widget, tk.Label):
            config["bg"] = colores["panel"] if isinstance(widget.master, tk.LabelFrame) else colores["fondo"]
            config["fg"] = colores["texto"]
        elif isinstance(widget, tk.Button):
            config["bg"] = widget["bg"] if str(widget["bg"]).startswith("#") else colores["panel"]
            config["fg"] = colores["texto"]
        elif isinstance(widget, ttk.Entry):
            pass
        elif isinstance(widget, ttk.Treeview):
            pass

        if config:
            try:
                widget.configure(**config)
            except tk.TclError:
                pass

        for child in widget.winfo_children():
            self._aplicar_colores_recursivo(child, colores)

    def on_closing(self):
        if messagebox.askokcancel("Salir", "¿Desea salir de StockMaster Pro?"):
            self.root.destroy()

    def ajustar_stock(self, sentido):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Atención", "Seleccione un producto para ajustar el stock.")
            return

        try:
            cantidad = int(self.stock_cantidad_var.get())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error de Datos", "Ingrese un número entero positivo para ajustar el stock.")
            return

        pid_val = self.tree.item(selected_item)['values'][0]
        pid = str(pid_val)
        producto = self.gestor.productos.get(pid)
        if producto is None:
            try:
                producto = self.gestor.productos.get(int(pid_val))
            except Exception:
                producto = None

        if producto is None:
            messagebox.showerror("Error", "No se encontró el producto seleccionado.")
            return

        nuevo_stock = producto.cantidad + (cantidad * sentido)
        producto.cantidad = nuevo_stock
        self.gestor.guardar_datos()
        self.actualizar_tabla()

        accion = "sumado" if sentido > 0 else "restado"
        messagebox.showinfo("Stock actualizado", f"Se ha {accion} {cantidad} unidades al producto {pid}. Nuevo stock: {nuevo_stock}.")

    def agregar_producto(self):
        try:
            pid = self.entries["ID Único:"].get().strip()
            nombre = self.entries["Nombre:"].get().strip()
            cat = self.entries["Categoría:"].get().strip()
            qty = int(self.entries["Cantidad:"].get())
            price = float(self.entries["Precio ($):"].get())

            if not pid or not nombre:
                raise ValueError("ID y Nombre son obligatorios.")

            if pid in self.gestor.productos:
                messagebox.showerror("Error", "Este ID ya existe en el sistema.")
                return

            nuevo = Producto(pid, nombre, cat, qty, price)
            self.gestor.productos[pid] = nuevo
            self.gestor.guardar_datos()
            
            self.actualizar_tabla()
            self.limpiar_formulario()
            messagebox.showinfo("Éxito", "Producto registrado correctamente.")
            
        except ValueError as e:
            messagebox.showerror("Error de Datos", f"Por favor verifique los campos: {e}")

    def eliminar_producto(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Atención", "Seleccione un producto para eliminar.")
            return
        
        pid = self.tree.item(selected_item)['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el producto {pid}?"):
            if pid in self.gestor.productos:
                del self.gestor.productos[pid]
                self.gestor.guardar_datos()
                self.actualizar_tabla()

    def actualizar_tabla(self, filtro=""):
        filtro = filtro.strip().lower()
        seleccionado = self.tree.selection()
        seleccion_id = None
        if seleccionado:
            try:
                seleccion_id = self.tree.item(seleccionado[0])['values'][0]
            except Exception:
                seleccion_id = None

        # Limpiar tabla actual
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Llenar con datos actualizados
        for p in self.gestor.productos.values():
            if filtro:
                texto_producto = f"{p.id_producto} {p.nombre} {p.categoria}".lower()
                if filtro not in texto_producto:
                    continue
            fila_tags = ("sin_stock",) if p.cantidad <= 0 else ()
            item_id = self.tree.insert("", "end", values=(p.id_producto, p.nombre, p.categoria, p.cantidad, f"${p.precio:.2f}"), tags=fila_tags)
            if seleccion_id is not None and str(p.id_producto) == str(seleccion_id):
                self.tree.selection_set(item_id)
                self.tree.focus(item_id)

    def limpiar_formulario(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = InventarioApp(root)
    root.mainloop()