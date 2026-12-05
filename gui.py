"""Tkinter in English.

Run with:  python gui.py

The GUI contains no business logic: every operation goes through GestorFJ, so all
validations, custom exceptions and log entries behave exactly as in main.py.
Errors never close the window; they are logged, shown in a dialog and in the status bar.
"""
try:
    import tkinter as tk
    from tkinter import messagebox, ttk
except ImportError:  
    raise SystemExit("Tkinter is not available in this Python installation. "
                     "On Linux install it with: sudo apt install python3-tk")

from excepciones import DatoInvalidoError, ErrorSoftwareFJ, ParametroFaltanteError
from gestor import GestorFJ
from logger import RUTA_LOG, log
from reserva import CANCELADA, CONFIRMADA, PENDIENTE, PROCESADA
from servicios import AlquilerEquipo, Asesoria, IVA, ReservaSala

SERVICE_TYPES = {
    "Room booking": (ReservaSala, "Capacity (people)", "capacidad", True),
    "Equipment rental": (AlquilerEquipo, "Equipment type", "tipo_equipo", False),
    "Specialized consulting": (Asesoria, "Specialty", "especialidad", False),
}
TYPE_LABEL = {cls: label for label, (cls, *_rest) in SERVICE_TYPES.items()}
STATUS_LABEL = {PENDIENTE: "Pending", CONFIRMADA: "Confirmed", PROCESADA: "Processed", CANCELADA: "Cancelled"}

OK_COLOR, ERR_COLOR = "#1b7f3b", "#b3261e"


def parse_number(text, label, integer=False):
    """Converts text typed by the user; raises project exceptions (chained) on failure."""
    text = str(text).strip().replace(",", ".")
    if not text:
        raise ParametroFaltanteError(f"{label} is required")
    try:
        return int(text) if integer else float(text)
    except ValueError as e:
        raise DatoInvalidoError(f"{label} must be a {'whole ' if integer else ''}number (got {text!r})") from e


class App(ttk.Frame):
    def __init__(self, master, gestor=None):
        super().__init__(master, padding=8)
        self.gestor = gestor or GestorFJ()
        self.client_map, self.service_map = {}, {}
        self.pack(fill="both", expand=True)

        self.status = tk.StringVar(value="Ready.")
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self.tab_clients = ttk.Frame(notebook, padding=10)
        self.tab_services = ttk.Frame(notebook, padding=10)
        self.tab_res = ttk.Frame(notebook, padding=10)
        self.tab_log = ttk.Frame(notebook, padding=10)
        for tab, name in ((self.tab_clients, "Clients"), (self.tab_services, "Services"),
                          (self.tab_res, "Reservations"), (self.tab_log, "Event log")):
            notebook.add(tab, text=name)

        self._build_clients()
        self._build_services()
        self._build_reservations()
        self._build_log()

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(6, 0))
        self.status_label = ttk.Label(bar, textvariable=self.status, anchor="w")
        self.status_label.pack(side="left", fill="x", expand=True)
        self.sample_btn = ttk.Button(bar, text="Load sample data", command=self.load_sample_data)
        self.sample_btn.pack(side="right")

        self.refresh_all()
        log.info("GUI started")

    # helpers
    def ok(self, message):
        self.status.set(message)
        self.status_label.configure(foreground=OK_COLOR)
        self.refresh_all()

    def fail(self, title, detail):
        self.status.set(f"{title}: {detail}")
        self.status_label.configure(foreground=ERR_COLOR)
        self.refresh_all()
        messagebox.showerror(title, detail or "Unknown error")

    def input_error(self, title, error):
        """Errors found while reading the form (before reaching the manager) are logged too."""
        cause = f" | cause: {error.__cause__!r}" if error.__cause__ else ""
        log.error("%s (form input) -> %s: %s%s", title, type(error).__name__, error, cause)
        self.fail(title, str(error))

    @staticmethod
    def _tree(parent, columns, widths, height=10):
        frame = ttk.Frame(parent)
        tree = ttk.Treeview(frame, columns=[c for c, _ in columns], show="headings",
                            height=height, selectmode="browse")
        for (cid, title), width in zip(columns, widths):
            tree.heading(cid, text=title)
            tree.column(cid, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return frame, tree

    @staticmethod
    def _fill(tree, rows):
        selection = tree.selection()
        selected_id = str(tree.item(selection[0], "values")[0]) if selection else None
        tree.delete(*tree.get_children())
        for row in rows:
            item = tree.insert("", "end", values=row)
            if selected_id is not None and str(row[0]) == selected_id:
                tree.selection_set(item)  # keep the user's selection after a refresh

    @staticmethod
    def _field(parent, label, row, col=0, width=26, **kw):
        ttk.Label(parent, text=label).grid(row=row, column=col, sticky="w", padx=(0, 6), pady=3)
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var, width=width, **kw)
        entry.grid(row=row, column=col + 1, sticky="w", pady=3, padx=(0, 16))
        return var

    # clients
    def _build_clients(self):
        form = ttk.LabelFrame(self.tab_clients, text="New client", padding=10)
        form.pack(fill="x")
        self.c_name = self._field(form, "Full name", 0)
        self.c_doc = self._field(form, "ID number (6-12 digits)", 0, 2)
        self.c_email = self._field(form, "Email", 1)
        self.c_phone = self._field(form, "Phone (10 digits)", 1, 2)
        ttk.Button(form, text="Register client", command=self.add_client).grid(row=2, column=0, columnspan=2,
                                                                                sticky="w", pady=(8, 0))
        frame, self.t_clients = self._tree(
            self.tab_clients, [("id", "ID"), ("name", "Name"), ("doc", "ID number"),
                               ("email", "Email"), ("phone", "Phone")], [50, 220, 120, 240, 110])
        frame.pack(fill="both", expand=True, pady=(10, 0))

    def add_client(self):
        data = dict(nombre=self.c_name.get(), documento=self.c_doc.get(),
                    email=self.c_email.get(), telefono=self.c_phone.get())
        client = self.gestor.registrar_cliente(**data)
        if client is None:
            self.fail("Could not register client", self.gestor.ultimo_error)
            return
        for var in (self.c_name, self.c_doc, self.c_email, self.c_phone):
            var.set("")
        self.ok(f"Client registered: {client.nombre} (#{client.id})")

    # services
    def _build_services(self):
        form = ttk.LabelFrame(self.tab_services, text="New service", padding=10)
        form.pack(fill="x")
        ttk.Label(form, text="Service type").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=3)
        self.s_type = tk.StringVar(value=next(iter(SERVICE_TYPES)))
        combo = ttk.Combobox(form, textvariable=self.s_type, values=list(SERVICE_TYPES), state="readonly", width=24)
        combo.grid(row=0, column=1, sticky="w", pady=3, padx=(0, 16))
        combo.bind("<<ComboboxSelected>>", lambda _e: self._update_extra_label())
        self.s_name = self._field(form, "Service name", 0, 2)
        self.s_rate = self._field(form, "Rate per hour ($)", 1)
        self.s_extra_label = ttk.Label(form, text="")
        self.s_extra_label.grid(row=1, column=2, sticky="w", padx=(0, 6), pady=3)
        self.s_extra = tk.StringVar()
        ttk.Entry(form, textvariable=self.s_extra, width=26).grid(row=1, column=3, sticky="w", pady=3)
        self.s_available = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="Available", variable=self.s_available).grid(row=2, column=0, sticky="w", pady=3)
        ttk.Button(form, text="Create service", command=self.add_service).grid(row=2, column=1, sticky="w", pady=3)
        self._update_extra_label()

        frame, self.t_services = self._tree(
            self.tab_services, [("id", "ID"), ("type", "Type"), ("name", "Name"),
                                ("rate", "Rate / hour"), ("avail", "Available")], [50, 170, 230, 120, 90])
        frame.pack(fill="both", expand=True, pady=(10, 0))
        ttk.Button(self.tab_services, text="Toggle availability of selected service",
                   command=self.toggle_availability).pack(anchor="w", pady=(8, 0))

    def _update_extra_label(self):
        self.s_extra_label.configure(text=SERVICE_TYPES[self.s_type.get()][1])
        self.s_extra.set("")

    def add_service(self):
        cls, extra_label, keyword, integer = SERVICE_TYPES[self.s_type.get()]
        try:
            data = {"nombre": self.s_name.get(),
                    "tarifa_hora": parse_number(self.s_rate.get(), "Rate per hour"),
                    keyword: (parse_number(self.s_extra.get(), extra_label, integer=True) if integer
                              else self.s_extra.get().strip()),
                    "disponible": self.s_available.get()}
        except ErrorSoftwareFJ as e:
            self.input_error("Could not create service", e)
            return
        service = self.gestor.registrar_servicio(cls, **data)
        if service is None:
            self.fail("Could not create service", self.gestor.ultimo_error)
            return
        self.s_name.set("")
        self.s_rate.set("")
        self.s_extra.set("")
        self.ok(f"Service created: {service.nombre} (#{service.id})")

    def _selected(self, tree, items):
        selection = tree.selection()
        if not selection:
            return None
        ident = int(tree.item(selection[0], "values")[0])
        return next((obj for obj in items if obj.id == ident), None)

    def toggle_availability(self):
        service = self._selected(self.t_services, self.gestor.servicios)
        if service is None:
            self.fail("No service selected", "Select a service in the table first.")
            return
        service.disponible = not service.disponible
        state = "available" if service.disponible else "unavailable"
        log.info("Service #%s marked as %s from the GUI", service.id, state)
        self.ok(f"Service '{service.nombre}' is now {state}")

    # reservations
    def _build_reservations(self):
        form = ttk.LabelFrame(self.tab_res, text="New reservation / quote", padding=10)
        form.pack(fill="x")
        ttk.Label(form, text="Client").grid(row=0, column=0, sticky="w", padx=(0, 6), pady=3)
        self.r_client = tk.StringVar()
        self.r_client_box = ttk.Combobox(form, textvariable=self.r_client, state="readonly", width=30)
        self.r_client_box.grid(row=0, column=1, sticky="w", pady=3, padx=(0, 16))
        ttk.Label(form, text="Service").grid(row=0, column=2, sticky="w", padx=(0, 6), pady=3)
        self.r_service = tk.StringVar()
        self.r_service_box = ttk.Combobox(form, textvariable=self.r_service, state="readonly", width=34)
        self.r_service_box.grid(row=0, column=3, sticky="w", pady=3)
        self.r_hours = self._field(form, "Duration (hours)", 1, width=12)
        self.r_discount = self._field(form, "Discount (%)", 1, 2, width=12)
        self.r_tax = tk.BooleanVar(value=True)
        buttons = ttk.Frame(form)
        buttons.grid(row=2, column=0, columnspan=4, sticky="w", pady=(6, 0))
        ttk.Button(buttons, text="Create reservation", command=self.add_reservation).pack(side="left")
        ttk.Checkbutton(buttons, text=f"Include {IVA:.0%} VAT in quote", variable=self.r_tax).pack(side="left", padx=14)
        ttk.Button(buttons, text="Quote cost", command=self.quote).pack(side="left")
        self.quote_label = ttk.Label(buttons, text="")
        self.quote_label.pack(side="left", padx=12)

        frame, self.t_res = self._tree(
            self.tab_res, [("id", "ID"), ("client", "Client"), ("service", "Service"),
                           ("hours", "Hours"), ("status", "Status"), ("total", "Total (with VAT)")],
            [50, 190, 200, 70, 100, 140])
        frame.pack(fill="both", expand=True, pady=(10, 0))
        actions = ttk.Frame(self.tab_res)
        actions.pack(anchor="w", pady=(8, 0))
        ttk.Label(actions, text="Selected reservation:").pack(side="left", padx=(0, 8))
        for text, action in (("Confirm", "confirmar"), ("Process", "procesar"), ("Cancel", "cancelar")):
            ttk.Button(actions, text=text, command=lambda a=action, t=text: self.operate(a, t)).pack(side="left", padx=3)
        ttk.Label(actions, text="(\"Process\" applies the discount typed above)").pack(side="left", padx=10)

    def _discount(self):
        text = self.r_discount.get().strip()
        return parse_number(text, "Discount (%)") / 100 if text else 0.0

    def add_reservation(self):
        client = self.client_map.get(self.r_client.get())
        service = self.service_map.get(self.r_service.get())
        try:
            hours = parse_number(self.r_hours.get(), "Duration (hours)")
        except ErrorSoftwareFJ as e:
            self.input_error("Could not create reservation", e)
            return
        reservation = self.gestor.crear_reserva(client, service, hours)
        if reservation is None:
            self.fail("Could not create reservation", self.gestor.ultimo_error)
            return
        self.r_hours.set("")
        self.ok(f"Reservation #{reservation.id} created (pending confirmation)")

    def quote(self):
        service = self.service_map.get(self.r_service.get())
        if service is None:
            self.fail("Could not quote", "Select a service first.")
            return
        try:
            hours = parse_number(self.r_hours.get(), "Duration (hours)")
            discount = self._discount()
        except ErrorSoftwareFJ as e:
            self.input_error("Could not quote", e)
            return
        total = self.gestor.cotizar(service, hours, IVA if self.r_tax.get() else None, discount)
        if total is None:
            self.quote_label.configure(text="")
            self.fail("Could not quote", self.gestor.ultimo_error)
            return
        self.quote_label.configure(text=f"Estimated cost: ${total:,.2f}")
        self.ok(f"Quote for '{service.nombre}': ${total:,.2f}")

    def operate(self, action, label):
        reservation = self._selected(self.t_res, self.gestor.reservas)
        kwargs = {}
        if action == "procesar":
            try:
                kwargs["descuento"] = self._discount()
            except ErrorSoftwareFJ as e:
                self.input_error("Could not process reservation", e)
                return
        result = self.gestor.operar_reserva(reservation, action, **kwargs)
        if reservation is None or self.gestor.ultimo_error:
            self.fail(f"Could not {label.lower()} reservation", self.gestor.ultimo_error)
            return
        extra = f" - total ${result:,.2f}" if action == "procesar" and result is not None else ""
        self.ok(f"Reservation #{reservation.id}: {label.lower()} done{extra}")

    # log
    def _build_log(self):
        top = ttk.Frame(self.tab_log)
        top.pack(fill="x")
        ttk.Label(top, text=f"File: {RUTA_LOG}").pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh_log).pack(side="right")
        box = ttk.Frame(self.tab_log)
        box.pack(fill="both", expand=True, pady=(8, 0))
        self.log_text = tk.Text(box, wrap="none", height=18, state="disabled", font=("Courier", 9))
        ys = ttk.Scrollbar(box, orient="vertical", command=self.log_text.yview)
        xs = ttk.Scrollbar(box, orient="horizontal", command=self.log_text.xview)
        self.log_text.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right", fill="y")
        xs.pack(side="bottom", fill="x")
        self.log_text.pack(side="left", fill="both", expand=True)
        self.log_text.tag_configure("ERROR", foreground=ERR_COLOR)
        self.log_text.tag_configure("CRITICAL", foreground=ERR_COLOR, font=("Courier", 9, "bold"))

    def refresh_log(self):
        try:
            with open(RUTA_LOG, encoding="utf-8") as handle:
                lines = handle.readlines()[-400:]
        except OSError as e:
            lines = [f"Could not read the log file: {e}\n"]
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        for line in lines:
            tag = next((t for t in ("CRITICAL", "ERROR") if f"| {t}" in line), None)
            self.log_text.insert("end", line, tag or ())
        self.log_text.configure(state="disabled")
        self.log_text.see("end")

    # refresh / sample data
    def refresh_all(self):
        g = self.gestor
        self._fill(self.t_clients, [(c.id, c.nombre, c.documento, c.email, c.telefono) for c in g.clientes])
        self._fill(self.t_services, [(s.id, TYPE_LABEL.get(type(s), type(s).__name__), s.nombre,
                                      f"${s.tarifa_hora:,.0f}", "Yes" if s.disponible else "No")
                                     for s in g.servicios])
        self._fill(self.t_res, [(r.id, r.cliente.nombre, r.servicio.nombre, f"{r.horas:g}",
                                 STATUS_LABEL.get(r.estado, r.estado),
                                 f"${r.costo_final:,.2f}" if r.costo_final is not None else "-")
                                for r in g.reservas])
        self.client_map = {f"#{c.id} {c.nombre}": c for c in g.clientes}
        self.service_map = {f"#{s.id} {s.nombre}": s for s in g.servicios}
        self.r_client_box.configure(values=list(self.client_map))
        self.r_service_box.configure(values=list(self.service_map))
        if self.r_client.get() not in self.client_map:
            self.r_client.set("")
        if self.r_service.get() not in self.service_map:
            self.r_service.set("")
        self.refresh_log()

    def load_sample_data(self):
        g = self.gestor
        g.registrar_cliente(nombre="Ana Perez", documento="1045678901", email="ana@correo.com", telefono="3001234567")
        g.registrar_cliente(nombre="Luis Gomez", documento="79123456", email="luis@correo.com", telefono="3109876543")
        g.registrar_servicio(ReservaSala, nombre="Innovation Room", tarifa_hora=80000, capacidad=10)
        g.registrar_servicio(AlquilerEquipo, nombre="Pro Laptop", tarifa_hora=15000, tipo_equipo="Laptop")
        g.registrar_servicio(Asesoria, nombre="Cloud Consulting", tarifa_hora=120000, especialidad="Cloud architecture")
        self.sample_btn.state(["disabled"])
        self.ok("Sample data loaded (2 clients, 3 services).")


def main():
    root = tk.Tk()
    root.title("Software FJ - Management System")
    root.geometry("940x640")
    root.minsize(820, 560)
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    App(root)

    def on_close():
        log.info("GUI closed")
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
