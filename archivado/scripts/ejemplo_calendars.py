"""
Ejemplo de Uso - CalendarManager
Demuestra todas las funcionalidades del módulo de calendarios
"""

from datetime import date, timedelta
from niif_valuation import CalendarManager


def ejemplo_basico():
    """Ejemplo básico de creación y uso del CalendarManager."""
    print("=" * 80)
    print("EJEMPLO 1: Creación Básica de CalendarManager")
    print("=" * 80)
    
    # Crear gestor de calendario con feriados argentinos 2024-2026
    feriados = [
        # 2024
        '2024-01-01',  # Año Nuevo
        '2024-02-12',  # Carnaval
        '2024-02-13',  # Carnaval
        '2024-03-24',  # Día de la Memoria
        '2024-03-29',  # Viernes Santo
        '2024-04-02',  # Malvinas
        '2024-05-01',  # Día del Trabajador
        '2024-05-25',  # Revolución de Mayo
        '2024-06-20',  # Día de la Bandera
        '2024-07-09',  # Independencia
        '2024-08-17',  # San Martín (pasado al lunes)
        '2024-10-12',  # Día de la Raza (pasado al lunes)
        '2024-11-18',  # Soberanía Nacional (pasado al lunes)
        '2024-12-08',  # Inmaculada Concepción (pasado al lunes)
        '2024-12-25',  # Navidad
        
        # 2025
        '2025-01-01',  # Año Nuevo
        '2025-03-03',  # Carnaval
        '2025-03-04',  # Carnaval
        '2025-03-24',  # Día de la Memoria
        '2025-04-02',  # Malvinas
        '2025-04-18',  # Viernes Santo
        '2025-05-01',  # Día del Trabajador
        '2025-05-25',  # Revolución de Mayo
        '2025-06-16',  # Día de la Bandera (pasado al lunes)
        '2025-06-20',  # Paso a la Inmortalidad del Gral. Güemes
        '2025-07-09',  # Independencia
        '2025-08-18',  # San Martín (pasado al lunes)
        '2025-10-13',  # Día de la Raza (pasado al lunes)
        '2025-11-24',  # Soberanía Nacional
        '2025-12-08',  # Inmaculada Concepción
        '2025-12-24',  # Asueto Navideño
        '2025-12-30',  # Asueto Fin de Año
        '2025-12-25',  # Navidad
        
        # 2026
        '2026-01-01',  # Año Nuevo
        '2026-02-16',  # Carnaval
        '2026-02-17',  # Carnaval
        '2026-03-24',  # Día de la Memoria
        '2026-04-02',  # Malvinas
        '2026-04-03',  # Viernes Santo
        '2026-05-01',  # Día del Trabajador
        '2026-05-25',  # Revolución de Mayo
        '2026-06-15',  # Día de la Bandera (pasado al lunes)
        '2026-06-20',  # Paso a la Inmortalidad del Gral. Güemes (pasado al sábado)
        '2026-07-09',  # Independencia
        '2026-08-17',  # San Martín (pasado al lunes)
        '2026-10-12',  # Día de la Raza (pasado al lunes)
        '2026-11-23',  # Soberanía Nacional (pasado al lunes)
        '2026-12-08',  # Inmaculada Concepción
        '2026-12-25',  # Navidad
    ]
    
    calendario = CalendarManager(holidays=feriados)
    
    print(f"Calendario creado con {len(calendario.get_holidays())} feriados")
    print(f"Primeros 5 feriados: {calendario.get_holidays()[:5]}")
    print()


def ejemplo_dias_habiles():
    """Ejemplo de desplazamiento de fechas por días hábiles."""
    print("=" * 80)
    print("EJEMPLO 2: Desplazamiento por Días Hábiles")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-05-01', '2024-05-25'])
    
    # Caso 1: Adelantar días hábiles
    fecha_inicial = date(2024, 4, 29)  # Lunes
    fecha_final = calendario.shift_date(fecha_inicial, 5, convention='business')
    print(f"5 días hábiles después de {fecha_inicial} (lunes): {fecha_final}")
    print(f"  (Salta el 1° de mayo que es feriado)")
    
    # Caso 2: Retroceder días hábiles
    fecha_inicial = date(2024, 5, 10)  # Viernes
    fecha_final = calendario.shift_date(fecha_inicial, -5, convention='business')
    print(f"5 días hábiles antes de {fecha_inicial}: {fecha_final}")
    
    # Caso 3: Desde un día no hábil
    fecha_inicial = date(2024, 5, 4)  # Sábado
    fecha_final = calendario.shift_date(fecha_inicial, 3, convention='business')
    print(f"3 días hábiles después de {fecha_inicial} (sábado): {fecha_final}")
    print(f"  (Ajusta primero al lunes 6, luego cuenta 3 días hábiles)")
    print()


def ejemplo_dias_calendario():
    """Ejemplo de desplazamiento por días calendario."""
    print("=" * 80)
    print("EJEMPLO 3: Desplazamiento por Días Calendario")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-05-01'])
    
    fecha_inicial = date(2024, 4, 25)
    
    # Días calendario (incluye fines de semana y feriados)
    fecha_final = calendario.shift_date(fecha_inicial, 10, convention='calendar')
    print(f"10 días calendario después de {fecha_inicial}: {fecha_final}")
    print(f"  (Cuenta todos los días, incluyendo fines de semana)")
    
    # Comparar con días hábiles
    fecha_final_habiles = calendario.shift_date(fecha_inicial, 10, convention='business')
    print(f"10 días hábiles después de {fecha_inicial}: {fecha_final_habiles}")
    print(f"  (Diferencia de {(fecha_final_habiles - fecha_final).days} días)")
    print()


def ejemplo_validaciones():
    """Ejemplo de validación de días hábiles y feriados."""
    print("=" * 80)
    print("EJEMPLO 4: Validación de Días Hábiles y Feriados")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-05-01', '2024-05-25'])
    
    # Verificar varios tipos de días
    fechas_prueba = [
        (date(2024, 5, 1), "1° de mayo (feriado)"),
        (date(2024, 5, 2), "2 de mayo (jueves)"),
        (date(2024, 5, 4), "4 de mayo (sábado)"),
        (date(2024, 5, 6), "6 de mayo (lunes)"),
        (date(2024, 5, 25), "25 de mayo (feriado)"),
    ]
    
    for fecha, descripcion in fechas_prueba:
        es_habil = calendario.is_business_day(fecha)
        es_feriado = calendario.is_holiday(fecha)
        dia_semana = fecha.strftime('%A')
        
        status = []
        if es_feriado:
            status.append("FERIADO")
        if not es_habil:
            if not es_feriado:
                status.append("FIN DE SEMANA")
        else:
            status.append("DÍA HÁBIL")
        
        print(f"{descripcion:30} - {dia_semana:10} - {', '.join(status)}")
    print()


def ejemplo_conteo_dias_habiles():
    """Ejemplo de conteo de días hábiles entre fechas."""
    print("=" * 80)
    print("EJEMPLO 5: Conteo de Días Hábiles Entre Fechas")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=[
        '2024-05-01',  # Día del Trabajador
        '2024-05-25',  # 25 de Mayo
    ])
    
    # Contar días hábiles en mayo
    inicio = date(2024, 5, 1)
    fin = date(2024, 5, 31)
    
    dias_habiles = calendario.count_business_days(inicio, fin)
    dias_totales = (fin - inicio).days
    
    print(f"Período: {inicio} hasta {fin}")
    print(f"Días totales: {dias_totales}")
    print(f"Días hábiles: {dias_habiles}")
    print(f"Días no hábiles: {dias_totales - dias_habiles}")
    print()
    
    # Contar días hábiles en una semana específica
    inicio_semana = date(2024, 4, 29)  # Lunes
    fin_semana = date(2024, 5, 3)  # Viernes
    
    dias_habiles_semana = calendario.count_business_days(inicio_semana, fin_semana)
    print(f"Semana del {inicio_semana} al {fin_semana}:")
    print(f"  Días hábiles esperados: 4 (lunes a jueves, 1° mayo es feriado)")
    print(f"  Días hábiles calculados: {dias_habiles_semana}")
    print()


def ejemplo_ajuste_convencion():
    """Ejemplo de ajuste a día hábil con diferentes convenciones."""
    print("=" * 80)
    print("EJEMPLO 6: Ajuste con Diferentes Convenciones")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-05-01'])
    
    # Fecha que cae en feriado
    fecha_original = date(2024, 5, 1)  # Miércoles, feriado
    
    print(f"Fecha original: {fecha_original} (miércoles, feriado)")
    print()
    
    # Convención: following (siguiente día hábil)
    fecha_siguiente = calendario.shift_date(fecha_original, 0, convention='business')
    print(f"Convención 'following': {fecha_siguiente}")
    print(f"  (Ajusta al siguiente día hábil: jueves 2 de mayo)")
    print()
    
    # Ejemplo con fin de semana
    fecha_sabado = date(2024, 5, 4)  # Sábado
    fecha_ajustada = calendario.shift_date(fecha_sabado, 0, convention='business')
    print(f"Fecha sábado: {fecha_sabado}")
    print(f"Ajustada a día hábil: {fecha_ajustada}")
    print(f"  (Ajusta al siguiente lunes)")
    print()


def ejemplo_uso_financiero():
    """Ejemplo de uso financiero típico: T-10 para CER."""
    print("=" * 80)
    print("EJEMPLO 7: Uso Financiero - Cálculo T-10 para CER")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=[
        '2024-09-02',  # Feriado ejemplo
    ])
    
    print("En Argentina, los bonos CER usan el valor del índice CER")
    print("de 10 días hábiles antes de la fecha de pago (T-10)")
    print()
    
    # Fecha de pago de cupón
    fecha_pago = date(2024, 9, 15)
    
    # Calcular fecha de fijación CER (T-10)
    fecha_fijacion = calendario.shift_date(fecha_pago, -10, convention='business')
    
    print(f"Fecha de pago de cupón: {fecha_pago} ({fecha_pago.strftime('%A')})")
    print(f"Fecha de fijación CER (T-10): {fecha_fijacion} ({fecha_fijacion.strftime('%A')})")
    print()
    
    # Verificar el conteo
    dias_habiles = calendario.count_business_days(fecha_fijacion, fecha_pago)
    print(f"Verificación: {dias_habiles} días hábiles entre fijación y pago")
    print()


def ejemplo_multiples_periodos():
    """Ejemplo de generación de fechas para múltiples períodos."""
    print("=" * 80)
    print("EJEMPLO 8: Generación de Serie de Fechas de Pago")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-12-25', '2025-01-01'])
    
    # Generar fechas de pago trimestrales
    fecha_inicio = date(2024, 6, 15)
    num_pagos = 6
    
    print(f"Generando {num_pagos} fechas de pago trimestrales desde {fecha_inicio}:")
    print()
    
    fechas_pago = []
    fecha_actual = fecha_inicio
    
    for i in range(num_pagos):
        # Avanzar 3 meses (aproximadamente 90 días)
        fecha_tentativa = fecha_actual + timedelta(days=90)
        
        # Ajustar a día hábil si cae en fin de semana o feriado
        fecha_ajustada = calendario.shift_date(fecha_tentativa, 0, convention='business')
        
        fechas_pago.append(fecha_ajustada)
        print(f"  Pago {i+1}: {fecha_ajustada} ({fecha_ajustada.strftime('%A')})")
        
        fecha_actual = fecha_ajustada
    
    print()


def ejemplo_comparacion_convenciones():
    """Ejemplo comparando días calendario vs días hábiles."""
    print("=" * 80)
    print("EJEMPLO 9: Comparación Días Calendario vs Días Hábiles")
    print("=" * 80)
    
    calendario = CalendarManager(holidays=['2024-07-09'])
    
    fecha_inicial = date(2024, 7, 1)
    dias = 15
    
    # Calcular con ambas convenciones
    fecha_calendario = calendario.shift_date(fecha_inicial, dias, convention='calendar')
    fecha_habiles = calendario.shift_date(fecha_inicial, dias, convention='business')
    
    print(f"Fecha inicial: {fecha_inicial}")
    print(f"Desplazamiento: {dias} días")
    print()
    print(f"Con días CALENDARIO: {fecha_calendario}")
    print(f"  (Simplemente suma {dias} días)")
    print()
    print(f"Con días HÁBILES: {fecha_habiles}")
    print(f"  (Cuenta {dias} días hábiles, saltando fines de semana y feriados)")
    print()
    print(f"Diferencia: {(fecha_habiles - fecha_calendario).days} días")
    print()


def main():
    """Ejecutar todos los ejemplos."""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "EJEMPLOS DE USO - CalendarManager" + " " * 25 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    ejemplos = [
        ejemplo_basico,
        ejemplo_dias_habiles,
        ejemplo_dias_calendario,
        ejemplo_validaciones,
        ejemplo_conteo_dias_habiles,
        ejemplo_ajuste_convencion,
        ejemplo_uso_financiero,
        ejemplo_multiples_periodos,
        ejemplo_comparacion_convenciones,
    ]
    
    for ejemplo in ejemplos:
        ejemplo()
        input("Presiona ENTER para continuar al siguiente ejemplo...")
        print("\n")
    
    print("=" * 80)
    print("FIN DE LOS EJEMPLOS")
    print("=" * 80)


if __name__ == "__main__":
    main()
