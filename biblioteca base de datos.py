import datetime
import sqlite3
import sys

class Libro:
    def __init__(self, id_libro, titulo_libro, autor_libro):
        self.id_libro = id_libro
        self.titulo = titulo_libro
        self.autor = autor_libro
    
    def __str__(self):
        return f"ID: {self.id_libro}   Título: {self.titulo}   Autor: {self.autor}"

class Estudiante:
    def __init__ (self, id_estudiante, nombres_estudiante, apellidos_estudiante):
        self.id_estudiante = id_estudiante
        self.nombres = nombres_estudiante
        self.apellidos = apellidos_estudiante

    def __str__(self):
        return f"ID: {self.id_estudiante}   Nombres: {self.nombres}   Apellidos: {self.apellidos}"

class Prestamo:
    def __init__ (self, libro_titulo, estudiante_nombre, fecha_prestamo, fecha_devolucion):
        self.libro_titulo = libro_titulo
        self.estudiante_nombre = estudiante_nombre
        self.fecha_prestamo = fecha_prestamo
        self.fecha_devolucion = fecha_devolucion

    def __str__(self):
        estado = self.fecha_devolucion if self.fecha_devolucion else "Pendiente de devolución"
        return (f"    Préstamo    \n"
                f"Libro: {self.libro_titulo}\n"
                f"Estudiante: {self.estudiante_nombre}\n"
                f"Fecha de préstamo: {self.fecha_prestamo}\n"
                f"Fecha de devolución: {estado}\n"
                f"              ")
    
class Biblioteca:
    def __init__ (self, db_name):
        try:
            self.conexion = sqlite3.connect(db_name)
            self.cursor = self.conexion.cursor()
            self._crear_tablas()
        except sqlite3.Error as e:
            print(f"Error al conectar con la base de datos: {e}")
            sys.exit(1)

    def _crear_tablas(self):
        try:
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS libros (
                id_libro TEXT PRIMARY KEY,
                titulo TEXT NOT NULL,
                autor TEXT NOT NULL
            )
            """)
            
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id_estudiante TEXT PRIMARY KEY,
                nombres TEXT NOT NULL,
                apellidos TEXT NOT NULL
            )
            """)
            
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS prestamos (
                id_prestamo INTEGER PRIMARY KEY AUTOINCREMENT,
                id_libro TEXT NOT NULL,
                id_estudiante TEXT NOT NULL,
                fecha_prestamo TEXT NOT NULL,
                fecha_devolucion TEXT,
                FOREIGN KEY (id_libro) REFERENCES libros (id_libro),
                FOREIGN KEY (id_estudiante) REFERENCES estudiantes (id_estudiante)
            )
            """)
            self.conexion.commit()
        except sqlite3.Error as e:
            print(f"Error al crear las tablas: {e}")

    def _cargar_datos_iniciales(self):
        try:
            libros_iniciales = [
                ("L001", "Don Quijote de la Mancha", "Miguel de Cervantes Saavedra"),
                ("L002", "Historia de dos ciudades", "Charles Dickens"),
                ("L003", "El Señor de los Anillos", "J.R.R. Tolkien"),
                ("L004", "El Principito", "Antoine de Saint Exupéry"),
                ("L005", "Harry Potter y la piedra filosofal", "J.K. Rowling")
            ]
            self.cursor.executemany("INSERT OR IGNORE INTO libros (id_libro, titulo, autor) VALUES (?, ?, ?)", libros_iniciales)
            
            estudiantes_iniciales = [
                ("1092534548", "Gylmar", "Rodriguez"),
                ("1033097809", "Alejandro", "Olaya")
            ]
            self.cursor.executemany("INSERT OR IGNORE INTO estudiantes (id_estudiante, nombres, apellidos) VALUES (?, ?, ?)", estudiantes_iniciales)
            
            self.conexion.commit()
            print("\nDatos iniciales verificados y cargados (si es necesario).")
        
        except sqlite3.Error as e:
            print(f"Error al cargar datos iniciales: {e}")

    def agregar_libro(self, libro):
        try:
            self.cursor.execute("INSERT INTO libros (id_libro, titulo, autor) VALUES (?, ?, ?)",
                                (libro.id_libro, libro.titulo, libro.autor))
            self.conexion.commit()
            print(f"\n   Libro '{libro.titulo}' agregado con éxito.")
        except sqlite3.IntegrityError:
            print(f"\nError: El libro con ID {libro.id_libro} ya existe.")
    
    def agregar_estudiante(self, estudiante):
        try:
            self.cursor.execute("INSERT INTO estudiantes (id_estudiante, nombres, apellidos) VALUES (?, ?, ?)",
                                (estudiante.id_estudiante, estudiante.nombres, estudiante.apellidos))
            self.conexion.commit()
            print(f"\n   Estudiante '{estudiante.nombres} {estudiante.apellidos}' registrado con éxito.")
        except sqlite3.IntegrityError:
            print(f"\nError: Ya existe un estudiante con ese ID.")
    
    def buscar_libro(self, id_libro):
        self.cursor.execute("SELECT * FROM libros WHERE id_libro = ?", (id_libro,))
        fila = self.cursor.fetchone()
        if fila:
            return Libro(fila[0], fila[1], fila[2])
        return None
    
    def buscar_estudiante(self, id_estudiante):
        self.cursor.execute("SELECT * FROM estudiantes WHERE id_estudiante = ?", (id_estudiante,))
        fila = self.cursor.fetchone()
        if fila:
            return Estudiante(fila[0], fila[1], fila[2])
        return None

    def realizar_prestamo(self, id_libro, id_estudiante):
        libro_prestamo = self.buscar_libro(id_libro)
        estudiante_prestamo = self.buscar_estudiante(id_estudiante)

        if not libro_prestamo or not estudiante_prestamo:
            print("\nError: El ID del libro o del estudiante no existe.")
            return
        
        self.cursor.execute("SELECT * FROM prestamos WHERE id_libro = ? AND fecha_devolucion IS NULL", (id_libro,))
        prestamo_existente = self.cursor.fetchone()

        if prestamo_existente:
            print(f"\nError: El libro '{libro_prestamo.titulo}' ya se encuentra prestado.")
            return
        
        fecha_prestamo = datetime.date.today().strftime("%Y-%m-%d")
        try:
            self.cursor.execute("INSERT INTO prestamos (id_libro, id_estudiante, fecha_prestamo) VALUES (?, ?, ?)",
                                (id_libro, id_estudiante, fecha_prestamo))
            self.conexion.commit()
            
            print("\n   Préstamo realizado con éxito   ")
            print(f"Libro: {libro_prestamo.titulo}")
            print(f"Estudiante: {estudiante_prestamo.nombres} {estudiante_prestamo.apellidos}")
            print(f"Fecha: {fecha_prestamo}")
        except sqlite3.Error as e:
            print(f"Error al registrar el préstamo: {e}")
    
    def registrar_devolucion(self, id_libro):
        self.cursor.execute("SELECT id_prestamo, id_libro FROM prestamos WHERE id_libro = ? AND fecha_devolucion IS NULL", (id_libro,))
        prestamo_a_devolver = self.cursor.fetchone()

        if not prestamo_a_devolver:
            print(f"\nError: No se encontró un préstamo activo para el libro con ID {id_libro}.")
            return
        
        fecha_devolucion = datetime.date.today().strftime("%Y-%m-%d")
        try:
            id_prestamo_actual = prestamo_a_devolver[0] 
            self.cursor.execute("UPDATE prestamos SET fecha_devolucion = ? WHERE id_prestamo = ?",
                                (fecha_devolucion, id_prestamo_actual))
            self.conexion.commit()

            print("\n   Devolución registrada con éxito   ")
            libro_devuelto = self.buscar_libro(id_libro)
            print(f"Libro: '{libro_devuelto.titulo}'")
            print(f"Fecha de devolución: {fecha_devolucion}")
        
        except sqlite3.Error as e:
            print(f"Error al registrar la devolución: {e}")

    def mostrar_historial_prestamos(self):
        print("\n    Historial de Préstamos    ")
        
        self.cursor.execute("""
            SELECT 
                libros.titulo, 
                estudiantes.nombres, 
                estudiantes.apellidos, 
                prestamos.fecha_prestamo, 
                prestamos.fecha_devolucion
            FROM prestamos
            JOIN libros ON prestamos.id_libro = libros.id_libro
            JOIN estudiantes ON prestamos.id_estudiante = estudiantes.id_estudiante
            ORDER BY prestamos.fecha_prestamo DESC
        """)
        
        historial = self.cursor.fetchall()

        if not historial:
            print("No hay préstamos registrados.")
            return
        
        for p in historial:
            prestamo_obj = Prestamo(
                libro_titulo=p[0],
                estudiante_nombre=f"{p[1]} {p[2]}",
                fecha_prestamo=p[3],
                fecha_devolucion=p[4]
            )
            print(prestamo_obj)

    def eliminar_estudiante(self, id_estudiante):
        try:
            if not self.buscar_estudiante(id_estudiante):
                print(f"\nError: No se encontró ningún estudiante con el ID {id_estudiante}.")
                return

            self.cursor.execute("DELETE FROM estudiantes WHERE id_estudiante = ?", (id_estudiante,))
            
            if self.cursor.rowcount > 0:
                self.conexion.commit()
                print(f"\n   Estudiante con ID {id_estudiante} eliminado con éxito.   ")

        except sqlite3.IntegrityError:
            print(f"\nError: No se puede eliminar al estudiante con ID {id_estudiante}.")
            print("El estudiante tiene un historial de préstamos asociado y no puede ser borrado.")
            self.conexion.rollback() 
        except sqlite3.Error as e:
            print(f"Error al intentar eliminar al estudiante: {e}")
            self.conexion.rollback()

    def eliminar_libro(self, id_libro):
        try:
            if not self.buscar_libro(id_libro):
                print(f"\nError: No se encontró ningún libro con el ID {id_libro}.")
                return

            self.cursor.execute("DELETE FROM libros WHERE id_libro = ?", (id_libro,))
            
            if self.cursor.rowcount > 0:
                self.conexion.commit()
                print(f"\n   Libro con ID {id_libro} eliminado con éxito.   ")

        except sqlite3.IntegrityError:
            print(f"\nError: No se puede eliminar el libro con ID {id_libro}.")
            print("El libro tiene un historial de préstamos asociado y no puede ser borrado.")
            self.conexion.rollback() 
        except sqlite3.Error as e:
            print(f"Error al intentar eliminar el libro: {e}")
            self.conexion.rollback()
    
    def get_todos_los_estudiantes(self):
        self.cursor.execute("SELECT * FROM estudiantes ORDER BY nombres, apellidos")
        filas = self.cursor.fetchall()
        estudiantes = []
        for fila in filas:
            estudiantes.append(Estudiante(fila[0], fila[1], fila[2]))
        return estudiantes

    def get_todos_los_libros(self):
        self.cursor.execute("SELECT * FROM libros ORDER BY titulo")
        filas = self.cursor.fetchall()
        libros = []
        for fila in filas:
            libros.append(Libro(fila[0], fila[1], fila[2]))
        return libros

    def buscar_libros_por_termino(self, termino):
        termino_busqueda = f"%{termino}%"
        
        self.cursor.execute("SELECT * FROM libros WHERE titulo LIKE ? OR autor LIKE ?", 
                            (termino_busqueda, termino_busqueda))
        
        filas = self.cursor.fetchall()
        
        libros_encontrados = []
        for fila in filas:
            libros_encontrados.append(Libro(fila[0], fila[1], fila[2]))
        
        return libros_encontrados

    def buscar_prestamos_activos_por_estudiante(self, id_estudiante):
        self.cursor.execute("""
            SELECT libros.id_libro, libros.titulo
            FROM prestamos
            JOIN libros ON prestamos.id_libro = libros.id_libro
            WHERE prestamos.id_estudiante = ? AND prestamos.fecha_devolucion IS NULL
        """, (id_estudiante,))
        
        return self.cursor.fetchall()

    def __del__(self):
        print("\nCerrando conexión con la base de datos...")
        self.conexion.close()

def gestionar_prestamos(biblioteca):
    print("\n--- Gestionar Préstamos ---")
    print("1. Realizar Préstamo")
    print("2. Registrar Devolución")
    print("0. Volver al Menú Principal")
    
    opcion = input("Ingrese una opción: ")

    if opcion == "1":
        print("\n   Nuevo Préstamo   ")
        id_libro = input("Introduce el ID del libro (ej. L001): ")
        id_estudiante = input("Introduce el ID del estudiante (ej. 1092...): ")
        biblioteca.realizar_prestamo(id_libro, id_estudiante)

    elif opcion == "2":
        print("\n   Registrar Devolución   ")
        id_libro_devuelto = input("Ingrese el ID del libro a devolver: ")
        biblioteca.registrar_devolucion(id_libro_devuelto)
    
    elif opcion == "0":
        return
    
    else:
        print("Opción no válida. Intente de nuevo.")

def gestionar_acciones_estudiante(biblioteca):
    print("\n--- Gestionar Estudiantes ---")
    print("1. Ver lista de estudiantes / Seleccionar Estudiante (para Prestar, Devolver o Eliminar)")
    print("2. Registrar Nuevo Estudiante")
    print("0. Volver al Menú Principal")
    
    opcion_gestion = input("Ingrese una opción: ")

    if opcion_gestion == "1":
        print("\n--- Lista de Estudiantes ---")
        estudiantes_encontrados = biblioteca.get_todos_los_estudiantes()

        if not estudiantes_encontrados:
            print("\nNo se encontraron estudiantes registrados.")
            return

        for i, est in enumerate(estudiantes_encontrados):
            print(f"{i + 1}. {est.nombres} {est.apellidos} (ID: {est.id_estudiante})")
        
        estudiante_seleccionado = None
        while True:
            try:
                seleccion = int(input(f"\nSeleccione un estudiante (1-{len(estudiantes_encontrados)}) o 0 para salir al menú principal: "))
                
                if seleccion == 0:
                    return
                
                if 1 <= seleccion <= len(estudiantes_encontrados):
                    estudiante_seleccionado = estudiantes_encontrados[seleccion - 1]
                    break
                else:
                    print("Selección fuera de rango. Intente de nuevo.")
            except ValueError:
                print("Error: Ingrese un número válido.")

        if not estudiante_seleccionado:
            return

        print(f"\n--- Acciones para: {estudiante_seleccionado.nombres} {estudiante_seleccionado.apellidos} ---")
        print("1. Realizar Préstamo")
        print("2. Registrar Devolución")
        print("3. Eliminar Estudiante")
        print("0. Volver al Menú Principal")
        
        op_accion = input("Ingrese una acción: ")

        if op_accion == "1":
            print("\n   Nuevo Préstamo   ")
            id_libro = input("Introduce el ID del libro (ej. L001): ")
            biblioteca.realizar_prestamo(id_libro, estudiante_seleccionado.id_estudiante)
        
        elif op_accion == "2":
            print("\n   Registrar Devolución   ")
            
            prestamos_activos = biblioteca.buscar_prestamos_activos_por_estudiante(estudiante_seleccionado.id_estudiante)
            
            if not prestamos_activos:
                print(f"El estudiante {estudiante_seleccionado.nombres} no tiene préstamos activos.")
                return
            
            print(f"Préstamos activos de {estudiante_seleccionado.nombres}:")
            for id_lib, titulo in prestamos_activos:
                print(f"  - ID: {id_lib}, Título: {titulo}")
            
            id_libro_devuelto = input("Ingrese el ID del libro a devolver: ")
            
            if any(id_lib == id_libro_devuelto for id_lib, titulo in prestamos_activos):
                biblioteca.registrar_devolucion(id_libro_devuelto)
            else:
                print(f"\nError: El estudiante no tiene un préstamo activo del libro con ID {id_libro_devuelto}.")

        elif op_accion == "3":
            print("\n   Eliminar Estudiante   ")
            confirmacion = input(f"¿Está seguro que desea eliminar a {estudiante_seleccionado.nombres}? (s/n): ").lower()
            
            if confirmacion == 's':
                biblioteca.eliminar_estudiante(estudiante_seleccionado.id_estudiante)
            else:
                print("Eliminación cancelada.")

        elif op_accion == "0":
            return
        
        else:
            print("Acción no válida.")

    elif opcion_gestion == "2":
        print("\n   Registro de Nuevo Estudiante   ")
            
        while True:
            id_nuevo = input("Ingrese el nuevo ID del estudiante: ")
            if id_nuevo.isdigit():
                break
            else:
                print("Error: El ID solo debe contener números. Intente de nuevo.")

        while True:
            nombres_nuevos = input("Ingrese los nombres del estudiante: ")
            if nombres_nuevos.replace(" ", "").isalpha() and nombres_nuevos.strip():
                break
            else:
                print("Error: Los nombres solo deben contener letras y espacios. Intente de nuevo.")

        while True:
            apellidos_nuevos = input("Ingrese los apellidos del estudiante: ")
            if apellidos_nuevos.replace(" ", "").isalpha() and apellidos_nuevos.strip():
                break
            else:
                print("Error: Los apellidos solo deben contener letras y espacios. Intente de nuevo.")

        if biblioteca.buscar_estudiante(id_nuevo):
            print("\nError: Ya existe un estudiante con ese ID.")
        else:
            nuevo_estudiante = Estudiante(id_nuevo, nombres_nuevos.title(), apellidos_nuevos.title())
            biblioteca.agregar_estudiante(nuevo_estudiante)
    
    elif opcion_gestion == "0":
        return
    
    else:
        print("Opción no válida. Intente de nuevo.")

def gestionar_acciones_libro(biblioteca):
    print("\n--- Gestionar Libros ---")
    print("1. Ver lista de libros / Seleccionar Libro (para Prestar o Eliminar)")
    print("2. Registrar Nuevo Libro")
    print("0. Volver al Menú Principal")

    opcion_gestion = input("Ingrese una opción: ")

    if opcion_gestion == "1":
        print("\n--- Catálogo de Libros ---")
        libros_encontrados = biblioteca.get_todos_los_libros()

        if not libros_encontrados:
            print("\nNo se encontraron libros registrados.")
            return

        for i, lib in enumerate(libros_encontrados):
            print(f"{i + 1}. {lib.titulo} por {lib.autor} (ID: {lib.id_libro})")
        
        libro_seleccionado = None
        while True:
            try:
                seleccion = int(input(f"\nSeleccione un libro (1-{len(libros_encontrados)}) o 0 para cancelar: "))
                
                if seleccion == 0:
                    return
                
                if 1 <= seleccion <= len(libros_encontrados):
                    libro_seleccionado = libros_encontrados[seleccion - 1]
                    break
                else:
                    print("Selección fuera de rango. Intente de nuevo.")
            except ValueError:
                print("Error: Ingrese un número válido.")

        if not libro_seleccionado:
            return

        print(f"\n--- Acciones para: {libro_seleccionado.titulo} ---")
        print("1. Realizar Préstamo")
        print("2. Eliminar Libro")
        print("0. Volver al Menú Principal")
        
        op_accion = input("Ingrese una acción: ")

        if op_accion == "1":
            print(f"\n   Nuevo Préstamo para el libro '{libro_seleccionado.titulo}'   ")
            
            while True:
                id_estudiante = input("Introduce el ID del estudiante: ")
                if id_estudiante.isdigit():
                    break
                else:
                    print("Error: El ID del estudiante solo debe contener números.")

            biblioteca.realizar_prestamo(libro_seleccionado.id_libro, id_estudiante)
        
        elif op_accion == "2":
            print("\n   Eliminar Libro   ")
            confirmacion = input(f"¿Está seguro que desea eliminar '{libro_seleccionado.titulo}'? (s/n): ").lower()
            
            if confirmacion == 's':
                biblioteca.eliminar_libro(libro_seleccionado.id_libro)
            else:
                print("Eliminación cancelada.")

        elif op_accion == "0":
            return
        
        else:
            print("Acción no válida.")
    
    elif opcion_gestion == "2":
        print("\n   Registro de Nuevo Libro   ")

        while True:
            id_nuevo = input("Ingrese el nuevo ID del libro (ej. L006): ")
            if id_nuevo.strip():
                break
            else:
                print("Error: El ID no puede estar vacío.")

        while True:
            titulo_nuevo = input("Ingrese el título del libro: ")
            if titulo_nuevo.strip():
                break
            else:
                print("Error: El título no puede estar vacío.")

        while True:
            autor_nuevo = input("Ingrese el autor del libro: ")
            if autor_nuevo.replace(" ", "").isalpha() and autor_nuevo.strip():
                break
            else:
                print("Error: El autor solo debe contener letras y espacios.")

        if biblioteca.buscar_libro(id_nuevo):
            print(f"\nError: Ya existe un libro con el ID {id_nuevo}.")
        else:
            nuevo_libro = Libro(id_nuevo, titulo_nuevo.title(), autor_nuevo.title())
            biblioteca.agregar_libro(nuevo_libro)
    
    elif opcion_gestion == "0":
        return

    else:
        print("Opción no válida. Intente de nuevo.")


def main():
    biblioteca = Biblioteca("biblioteca.db")
    biblioteca._cargar_datos_iniciales()
    
    while True:
        print("\n      Menú Biblioteca     ")
        print("1. Gestionar Préstamos Y Devoluciones")
        print("2. Gestionar Estudiantes")
        print("3. Gestionar Libros")
        print("4. Ver Historial de Préstamos")
        print("0. Salir")
        
        opcion = input("Ingrese una opción: ")

        if opcion == "1":
            gestionar_prestamos(biblioteca)

        elif opcion == "2":
            gestionar_acciones_estudiante(biblioteca)
        
        elif opcion == "3":
            gestionar_acciones_libro(biblioteca)
        
        elif opcion == "4":
            biblioteca.mostrar_historial_prestamos()

        elif opcion == "0":
            print("\nSaliendo del programa...")
            break
        
        else:
            print("\nOpción no válida, intente de nuevo. ")

if __name__ == "__main__":
    main()