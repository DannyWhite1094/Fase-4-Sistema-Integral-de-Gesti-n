"""Simulación de operaciones."""
from gestor import GestorFJ
from logger import RUTA_LOG, log
from servicios import AlquilerEquipo, Asesoria, ReservaSala


def main():
    log.info("===== INICIO DE SIMULACIÓN =====")
    g = GestorFJ()

    print("\n--- Clientes ---")
    ana = g.registrar_cliente(nombre="Ana Pérez", documento="1045678901", email="ana@correo.com", telefono="3001234567")   
    luis = g.registrar_cliente(nombre="Luis Gómez", documento="79123456", email="luis@correo.com", telefono="3109876543")   
    g.registrar_cliente(nombre="", documento="123456", email="x@correo.com", telefono="3001234567")                          
    g.registrar_cliente(nombre="Marta Ruiz", documento="12ab", email="marta@correo.com", telefono="3001234567")              
    g.registrar_cliente(nombre="Pedro Díaz", documento="98765432", email="correo-malo", telefono="3001234567")               
    g.registrar_cliente(nombre="Sofía Mora", documento="55667788", email="sofia@correo.com")                                  

    print("\n--- Servicios ---")
    sala = g.registrar_servicio(ReservaSala, nombre="Sala Innovación", tarifa_hora=80000, capacidad=10)                      
    equipo = g.registrar_servicio(AlquilerEquipo, nombre="Portátil Pro", tarifa_hora=15000, tipo_equipo="Portátil")          
    asesoria = g.registrar_servicio(Asesoria, nombre="Asesoría Cloud", tarifa_hora=120000, especialidad="Arquitectura cloud")  
    g.registrar_servicio(ReservaSala, nombre="Sala Fantasma", tarifa_hora=-5, capacidad=4)                                   
    g.registrar_servicio(Asesoria, nombre="Asesoría sin tema", tarifa_hora=90000)                                             
    equipo_off = g.registrar_servicio(AlquilerEquipo, nombre="Proyector 4K", tarifa_hora=30000, tipo_equipo="Proyector", disponible=False)  
    print("\n--- Polimorfismo: descripciones y costos (sobrecarga con parámetros opcionales) ---")
    for s in g.servicios:
        print("  ", s)
    print(f"   Sala 3h base:                 ${sala.calcular_costo(3):,.2f}")
    print(f"   Sala 3h + IVA 19%:            ${sala.calcular_costo(3, impuesto=0.19):,.2f}")
    print(f"   Sala 3h con 10% desc.:        ${sala.calcular_costo(3, descuento=0.10):,.2f}")
    print(f"   Sala 3h IVA 19% y 10% desc.:  ${sala.calcular_costo(3, 0.19, 0.10):,.2f}")
    print(f"   Asesoría 3h (paquete) + IVA:  ${asesoria.calcular_costo(3, impuesto=0.19):,.2f}")

    print("\n--- Reservas ---")
    r1 = g.crear_reserva(ana, sala, 3)                  
    r2 = g.crear_reserva(luis, equipo, 24)              
    r3 = g.crear_reserva(ana, asesoria, 10)             
    r4 = g.crear_reserva(luis, equipo_off, 2)           
    r5 = g.crear_reserva(None, sala, 2)                 

    print("\n--- Confirmar / procesar / cancelar ---")
    g.operar_reserva(r1, "confirmar")                   
    g.operar_reserva(r1, "confirmar")                   
    g.operar_reserva(r2, "procesar")                    
    g.operar_reserva(r1, "procesar", descuento=0.10)    
    g.operar_reserva(r2, "confirmar")                   
    g.operar_reserva(r2, "procesar", descuento=1.5)     
    g.operar_reserva(r2, "cancelar")                    
    g.operar_reserva(r2, "cancelar")                    
    g.operar_reserva(r5, "confirmar")                   

    print("\n--- Resumen final (el sistema siguió activo) ---")
    for r in g.reservas:
        print("  ", r)
    print(f"   Clientes registrados: {len(g.clientes)} | Servicios: {len(g.servicios)} | Reservas: {len(g.reservas)}")
    print(f"   Total cobrado en reserva #{r1.id}: ${r1.costo_final:,.2f}")
    print(f"   Log de eventos y errores en: {RUTA_LOG}")
    log.info("===== FIN DE SIMULACIÓN =====")


if __name__ == "__main__":
    main()
