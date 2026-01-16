"""
Verificar conteo manual de días hábiles desde 28/11/2024
"""

from datetime import date, timedelta
from niif_valuation.calendars import CalendarManager

# Configurar calendario
feriados = [
    '2024-01-01', '2024-02-12', '2024-02-13', '2024-03-24',
    '2024-03-28', '2024-03-29', '2024-04-01', '2024-04-02',
    '2024-05-01', '2024-05-25', '2024-06-17', '2024-06-20',
    '2024-07-09', '2024-08-17', '2024-10-11', '2024-10-12',
    '2024-11-06', '2024-11-18', '2024-12-08', '2024-12-25',  # Quitado 20/11
]

calendar_manager = CalendarManager()
calendar_manager.load_holidays(feriados)

fecha_compra = date(2024, 11, 28)

print(f"Fecha de compra: {fecha_compra} ({fecha_compra.strftime('%A')})")
print()
print("Conteo manual de 10 días hábiles hacia atrás:")
print()

fecha_actual = fecha_compra
dias_habiles = 0

while dias_habiles < 10:
    fecha_actual -= timedelta(days=1)
    
    # Verificar si es día hábil
    es_fin_semana = fecha_actual.weekday() >= 5
    es_feriado = fecha_actual.strftime('%Y-%m-%d') in feriados
    
    if not es_fin_semana and not es_feriado:
        dias_habiles += 1
        print(f"Día {dias_habiles}: {fecha_actual} ({fecha_actual.strftime('%A')})")
    else:
        razon = "Fin de semana" if es_fin_semana else "Feriado"
        print(f"         {fecha_actual} ({fecha_actual.strftime('%A')}) - OMITIDO ({razon})")

print()
print(f"Resultado: 10 días hábiles antes de {fecha_compra} = {fecha_actual}")
print()

# Comparar con el método shift_date
fecha_calculada = calendar_manager.shift_date(fecha_compra, -10, convention='business')
print(f"Método shift_date: {fecha_calculada}")
print()

if fecha_calculada != fecha_actual:
    print(f"⚠️  DIFERENCIA: Manual={fecha_actual}, shift_date={fecha_calculada}")
else:
    print("✓ Ambos métodos coinciden")
