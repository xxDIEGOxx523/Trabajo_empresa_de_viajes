"""Interfaz de terminal para los flujos de administrador y cliente."""
from getpass import getpass


class TerminalInterface:
    def __init__(self, gestion_autenticacion, gestion_destinos, gestion_paquetes, gestion_reservas,
                 departure_dao, trip_stage_dao):
        self.gestion_autenticacion = gestion_autenticacion
        self.gestion_destinos = gestion_destinos
        self.gestion_paquetes = gestion_paquetes
        self.gestion_reservas = gestion_reservas
        self.departure_dao = departure_dao
        self.trip_stage_dao = trip_stage_dao

    @staticmethod
    def _mostrar_registros(titulo, registros):
        print(f"\n{titulo}")
        print("-" * len(titulo))
        if not registros:
            print("No hay registros disponibles.")
            return
        for registro in registros:
            print(" | ".join(f"{clave}: {valor}" for clave, valor in registro.items()))

    @staticmethod
    def _int(prompt, minimo=1):
        valor = input(prompt).strip()
        try:
            numero = int(valor)
        except ValueError:
            raise ValueError("Ingrese un número entero válido.")
        if numero < minimo:
            raise ValueError(f"El valor debe ser igual o superior a {minimo}.")
        return numero

    @staticmethod
    def _float(prompt, minimo=0):
        valor = input(prompt).strip().replace(",", ".")
        try:
            numero = float(valor)
        except ValueError:
            raise ValueError("Ingrese un monto numérico válido.")
        if numero < minimo:
            raise ValueError(f"El monto debe ser igual o superior a {minimo}.")
        return numero

    @staticmethod
    def _ejecutar_accion(accion):
        try:
            accion()
        except (ValueError, PermissionError) as error:
            print(f"No se pudo completar la operación: {error}")
        except Exception as error:
            print(f"Se produjo un error al guardar la operación: {error}")

    def iniciar(self):
        while True:
            print("\n====================================")
            print("          VIAJES AVENTURA")
            print("====================================")
            print("1. Registrarse como cliente")
            print("2. Iniciar sesión")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "1":
                self._ejecutar_accion(self._registrar_cliente)
            elif opcion == "2":
                self._ejecutar_accion(self._iniciar_sesion)
            elif opcion == "0":
                print("Sistema finalizado.")
                return
            else:
                print("Opción no válida. Intente nuevamente.")

    def _registrar_cliente(self):
        print("\nREGISTRO DE CLIENTE")
        name = input("Nombre completo: ")
        email = input("Correo electrónico: ")
        phone = input("Teléfono: ")
        password = getpass("Contraseña (mínimo 8 caracteres): ")
        user = self.gestion_autenticacion.register_customer(name, email, phone, password)
        print(f"Cuenta creada correctamente para {user['full_name']}. Ya puede iniciar sesión.")

    def _iniciar_sesion(self):
        email = input("Correo: ")
        password = getpass("Contraseña: ")
        user = self.gestion_autenticacion.login(email, password)
        print(f"Bienvenido/a, {user['full_name']} ({user['role']}).")
        if user["role"] == "admin":
            self._menu_administrador(user)
        else:
            self._menu_cliente(user)

    def _menu_administrador(self, usuario):
        while True:
            print("\n--- PANEL ADMINISTRADOR ---")
            print("1. Listar destinos")
            print("2. Registrar destino")
            print("3. Modificar destino")
            print("4. Desactivar destino")
            print("5. Crear paquete y salida programada")
            print("6. Consultar salidas disponibles")
            print("7. Consultar reservas y pasajeros")
            print("8. Registrar etapa del viaje")
            print("9. Actualizar etapa del viaje")
            print("0. Cerrar sesión")
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "0":
                print("Sesión cerrada.")
                return
            acciones = {
                "1": lambda: self._mostrar_registros("DESTINOS", self.gestion_destinos.list_destinations(usuario)),
                "2": lambda: self._crear_destino(usuario),
                "3": lambda: self._modificar_destino(usuario),
                "4": lambda: self._eliminar_destino(usuario),
                "5": lambda: self._crear_paquete(usuario),
                "6": lambda: self._mostrar_registros("SALIDAS DISPONIBLES", self.gestion_paquetes.get_offers(usuario)),
                "7": lambda: self._consultar_reservas(usuario),
                "8": lambda: self._registrar_etapa(usuario),
                "9": lambda: self._actualizar_etapa(usuario),
            }
            accion = acciones.get(opcion)
            if accion:
                self._ejecutar_accion(accion)
            else:
                print("Opción no válida. Intente nuevamente.")

    def _crear_destino(self, usuario):
        name = input("Nombre del destino: ")
        country = input("País: ")
        city = input("Ciudad: ")
        description = input("Descripción: ")
        cost = self._float("Costo base por persona: ")
        destination_id = self.gestion_destinos.create_destination(usuario, name, country, city, description, cost)
        print(f"Destino registrado con ID {destination_id}.")

    def _modificar_destino(self, usuario):
        destination_id = self._int("ID del destino: ")
        name = input("Nuevo nombre: ")
        country = input("País: ")
        city = input("Ciudad: ")
        description = input("Descripción: ")
        cost = self._float("Costo base: ")
        self.gestion_destinos.update_destination(usuario, destination_id, name, country, city, description, cost)
        print("Destino actualizado.")

    def _eliminar_destino(self, usuario):
        destination_id = self._int("ID del destino que desea desactivar: ")
        self.gestion_destinos.delete_destination(usuario, destination_id)
        print("Destino desactivado. Se conservan los registros históricos.")

    def _crear_paquete(self, usuario):
        self._mostrar_registros("DESTINOS ACTIVOS", self.gestion_destinos.list_destinations(usuario))
        name = input("Nombre del paquete: ")
        description = input("Descripción: ")
        ids = input("IDs de destinos separados por coma (ej. 1,3): ")
        destination_ids = [item.strip() for item in ids.split(",") if item.strip()]
        start = input("Fecha de salida (AAAA-MM-DD): ").strip()
        end = input("Fecha de regreso (AAAA-MM-DD): ").strip()
        cost = self._float("Costo por pasajero (CLP): ", minimo=0.01)
        capacity = self._int("Capacidad máxima de la salida: ")
        result = self.gestion_paquetes.create_package(
            usuario, name, description, destination_ids, start, end, cost, capacity
        )
        print(f"Paquete creado. ID paquete: {result['package_id']} | ID salida: {result['departure_id']}.")

    def _consultar_reservas(self, usuario):
        package_id = input("Filtrar por ID de paquete (Enter = todos): ").strip() or None
        date_from = input("Desde (AAAA-MM-DD, Enter = sin límite): ").strip() or None
        date_to = input("Hasta (AAAA-MM-DD, Enter = sin límite): ").strip() or None
        status = input("Estado confirmed/cancelled/completed (Enter = todos): ").strip() or None
        if package_id:
            package_id = int(package_id)
        reservas = self.gestion_reservas.get_admin_reservations(usuario, package_id, date_from, date_to, status)
        self._mostrar_registros("RESERVAS Y PASAJEROS POR PAQUETE / PERÍODO / ESTADO", reservas)
        for reserva in reservas:
            print(f"  Pasajeros reserva #{reserva['reservation_id']}: "
                  f"{', '.join(p['full_name'] for p in reserva['passengers'])}")

    def _seleccionar_salida(self, usuario):
        salidas = self.gestion_reservas.get_admin_departures(usuario)
        self._mostrar_registros("TODAS LAS SALIDAS PROGRAMADAS", salidas)
        return salidas

    def _registrar_etapa(self, usuario):
        self._seleccionar_salida(usuario)
        departure_id = self._int("ID de la salida: ")
        name = input("Nombre de la etapa: ")
        description = input("Descripción / observación: ")
        status = input("Estado (pending/in_progress/completed): ").strip()
        stage_id = self.gestion_reservas.create_stage(usuario, departure_id, name, description, status)
        print(f"Etapa registrada con ID {stage_id}; se guardó fecha y responsable.")

    def _actualizar_etapa(self, usuario):
        self._seleccionar_salida(usuario)
        departure_id = self._int("ID de la salida: ")
        stages = self.trip_stage_dao.get_departure_stages(departure_id)
        self._mostrar_registros("ETAPAS REGISTRADAS", stages)
        stage_id = self._int("ID de la etapa que actualizará: ")
        status = input("Nuevo estado (pending/in_progress/completed): ").strip()
        description = input("Nueva observación: ")
        self.gestion_reservas.update_stage(usuario, stage_id, status, description)
        print("Etapa actualizada. El cambio quedó registrado en el historial.")

    def _menu_cliente(self, usuario):
        while True:
            print("\n--- PANEL CLIENTE ---")
            print("1. Consultar oferta y cupos disponibles")
            print("2. Reservar una salida")
            print("3. Consultar mis reservas e historial de viaje")
            print("0. Cerrar sesión")
            opcion = input("Seleccione una opción: ").strip()
            if opcion == "0":
                print("Sesión cerrada.")
                return
            if opcion == "1":
                self._mostrar_registros("OFERTA DISPONIBLE", self.gestion_paquetes.get_offers(usuario))
            elif opcion == "2":
                self._ejecutar_accion(lambda: self._reservar(usuario))
            elif opcion == "3":
                self._ejecutar_accion(lambda: self._mostrar_historial(usuario))
            else:
                print("Opción no válida. Intente nuevamente.")

    def _reservar(self, usuario):
        salidas = self.gestion_paquetes.get_offers(usuario)
        self._mostrar_registros("OFERTA DISPONIBLE", salidas)
        departure_id = self._int("ID de salida que desea reservar: ")
        count = self._int("Cantidad de pasajeros: ")
        names = [input(f"Nombre completo del pasajero {i}: ").strip() for i in range(1, count + 1)]
        result = self.gestion_reservas.create_reservation(usuario, departure_id, names)
        print(f"Reserva #{result['reservation_id']} confirmada para {result['number_of_people']} pasajero(s).")
        print(f"Total: ${result['total_price']:,.0f} CLP")

    def _mostrar_historial(self, usuario):
        reservas = self.gestion_reservas.get_customer_history(usuario)
        if not reservas:
            print("Todavía no tiene reservas.")
            return
        for reserva in reservas:
            print(f"\nReserva #{reserva['reservation_id']} | {reserva['package_name']} | "
                  f"Salida: {reserva['departure_date']} | Estado: {reserva['status']} | "
                  f"Pasajeros: {reserva['number_of_people']} | Total: ${reserva['total_price']}")
            print("Pasajeros:")
            for pasajero in reserva["passengers"]:
                print(f"  - {pasajero['full_name']}")
            print("Avance del viaje:")
            if not reserva["stages"]:
                print("  Aún no se han registrado etapas.")
            for etapa in reserva["stages"]:
                print(f"  - {etapa['stage_name']}: {etapa['status']} | {etapa['updated_at']} | "
                      f"Responsable: {etapa['responsible_name']}")
                for cambio in etapa["history"]:
                    print(f"      Historial: {cambio['status']} - {cambio['changed_at']} - "
                          f"{cambio['responsible_name']}")
