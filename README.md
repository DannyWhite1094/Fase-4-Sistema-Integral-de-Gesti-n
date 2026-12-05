# Software – Sistema de gestión de clientes, servicios y reservas

Proyecto en Python 3.9+. Los únicos archivos usados son los **logs**.

## Ejecutar
```
cd Fase4SistemadeGestiondedatos
python main.py
```
El log se genera en `logs/Fase4SistemadeGestiondedatos.log`.

### Interfaz gráfica 
```
python gui.py
```

## Estructura
| Archivo | Contenido |
|---|---|
| `excepciones.py` | Jerarquía de excepciones personalizadas  |
| `logger.py` | Configuración del log en archivo |
| `entidades.py` | `EntidadBase` |
| `cliente.py` | `Cliente`: atributos privados , validaciones, propiedades |
| `servicios.py` | `Servicio` (abstracta) + `ReservaSala`, `AlquilerEquipo`, `Asesoria` |
| `reserva.py` | `Reserva`: estados PENDIENTE → CONFIRMADA → PROCESADA / CANCELADA |
| `gestor.py` | `GestorFJ`: listas internas y ejecución segura de operaciones |
| `main.py` | Simulación de 26 operaciones (válidas e inválidas) |
| `gui.py` | Tkinter en inglés |
