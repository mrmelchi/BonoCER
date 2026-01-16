"""
TX26 - Análisis con verificación manual de flujos

Este script verifica manualmente los cálculos vs. el precio de mercado
"""

from datetime import date
import pandas as pd

def main():
    print("=" * 80)
    print("ANÁLISIS MANUAL TX26")
    print("=" * 80)
    print()
    
    # Datos
    fecha_compra = date(2024, 11, 1)
    fecha_valuacion = date(2026, 1, 2)
    fecha_vencimiento = date(2026, 1, 26)
    
    precio_compra = 1970.01
    precio_mercado = 1153.50
    
    vn = 100.0
    tasa_cupon = 0.025
    
    # CER
    cer_base = 10000.0
    cer_compra = 145000.0  # Valor ajustado
    cer_valuacion = 220500.0  # Valor ajustado
    
    print("FECHAS:")
    print(f"  Compra:      {fecha_compra}")
    print(f"  Valuación:   {fecha_valuacion}")
    print(f"  Vencimiento: {fecha_vencimiento}")
    print(f"  Días al vencimiento desde valuación: {(fecha_vencimiento - fecha_valuacion).days}")
    print()
    
    print("CER:")
    print(f"  Base (emisión):  {cer_base:>12,.2f}")
    print(f"  Compra:          {cer_compra:>12,.2f} (ratio: {cer_compra/cer_base:.4f})")
    print(f"  Valuación:       {cer_valuacion:>12,.2f} (ratio: {cer_valuacion/cer_base:.4f})")
    print()
    
    # Calcular VN ajustado
    vn_ajustado_compra = vn * (cer_compra / cer_base)
    vn_ajustado_valuacion = vn * (cer_valuacion / cer_base)
    
    print("VALOR NOMINAL AJUSTADO:")
    print(f"  En compra:    ${vn_ajustado_compra:>12,.2f}")
    print(f"  En valuación: ${vn_ajustado_valuacion:>12,.2f}")
    print()
    
    # ESCENARIO 1: El bono vence el 26/01/2026 y solo queda el pago final
    print("=" * 80)
    print("ESCENARIO 1: Solo queda el pago final")
    print("=" * 80)
    print()
    
    # Flujo al vencimiento
    dias_cupon = (fecha_vencimiento - fecha_valuacion).days
    fraccion_año = dias_cupon / 365.0
    cupon_final = vn_ajustado_valuacion * tasa_cupon * fraccion_año
    principal = vn_ajustado_valuacion
    flujo_total = cupon_final + principal
    
    print(f"Flujo al 26/01/2026:")
    print(f"  Días desde valuación:  {dias_cupon}")
    print(f"  Fracción de año:       {fraccion_año:.6f}")
    print(f"  Cupón:                 ${cupon_final:>12,.2f}")
    print(f"  Principal:             ${principal:>12,.2f}")
    print(f"  Total:                 ${flujo_total:>12,.2f}")
    print()
    
    print(f"Precio de mercado:       ${precio_mercado:>12,.2f}")
    print(f"Diferencia:              ${(flujo_total - precio_mercado):>12,.2f}")
    print(f"Descuento:               {((precio_mercado / flujo_total - 1) * 100):>11,.2f}%")
    print()
    
    # Calcular TIR
    tir_diaria = (flujo_total / precio_mercado) - 1
    tir_anual = tir_diaria * (365 / dias_cupon)
    print(f"TIR (mercado):           {tir_anual * 100:>11,.2f}%")
    print()
    
    # ESCENARIO 2: Quedan cupones pendientes desde compra
    print("=" * 80)
    print("ESCENARIO 2: Todos los flujos desde compra")
    print("=" * 80)
    print()
    
    # Fechas de cupones (semestrales)
    fechas_cupon = [
        date(2025, 1, 26),
        date(2025, 7, 26),
        date(2026, 1, 26)
    ]
    
    flujos_desde_compra = []
    total_flujos = 0
    
    for i, fc in enumerate(fechas_cupon):
        if fc > fecha_compra:
            # Determinar fecha inicio
            if i == 0:
                fecha_inicio = fecha_compra
            else:
                fecha_inicio = fechas_cupon[i-1] if fechas_cupon[i-1] >= fecha_compra else fecha_compra
            
            dias = (fc - fecha_inicio).days
            fraccion = dias / 365.0
            
            # CER para este flujo (simplificado - usar CER valuacion para todos)
            vn_ajustado = vn * (cer_valuacion / cer_base)
            cupon = vn_ajustado * tasa_cupon * fraccion
            principal_pago = vn_ajustado if fc == fecha_vencimiento else 0
            total = cupon + principal_pago
            
            flujos_desde_compra.append({
                'fecha': fc,
                'dias': dias,
                'cupon': cupon,
                'principal': principal_pago,
                'total': total
            })
            total_flujos += total
            
            print(f"Flujo {fc}:")
            print(f"  Días:      {dias}")
            print(f"  Cupón:     ${cupon:>12,.2f}")
            print(f"  Principal: ${principal_pago:>12,.2f}")
            print(f"  Total:     ${total:>12,.2f}")
            print()
    
    print(f"TOTAL FLUJOS DESDE COMPRA: ${total_flujos:>12,.2f}")
    print(f"Precio de compra:          ${precio_compra:>12,.2f}")
    print(f"Diferencia:                ${(total_flujos - precio_compra):>12,.2f}")
    print()
    
    # Calcular TIR compra (aproximación)
    dias_totales = (fecha_vencimiento - fecha_compra).days
    rendimiento_total = (total_flujos / precio_compra) - 1
    tir_compra_anual = rendimiento_total * (365 / dias_totales)
    print(f"TIR de compra (aprox):     {tir_compra_anual * 100:>11,.2f}%")
    print()
    
    # ESCENARIO 3: Paridad técnica
    print("=" * 80)
    print("ESCENARIO 3: ¿Qué CER hace que el precio sea correcto?")
    print("=" * 80)
    print()
    
    # Si precio_mercado = VN_ajustado en la fecha de valuación
    # entonces: 1153.50 = 100 * (CER_real / CER_base)
    # CER_real = 1153.50 * CER_base / 100
    
    cer_implicito = (precio_mercado / vn) * cer_base
    print(f"CER implícito en el precio:    {cer_implicito:>12,.2f}")
    print(f"CER que usamos:                {cer_valuacion:>12,.2f}")
    print(f"Diferencia:                    {(cer_valuacion - cer_implicito):>12,.2f}")
    print()
    
    # CONCLUSIÓN
    print("=" * 80)
    print("CONCLUSIÓN")
    print("=" * 80)
    print()
    
    print("Los precios del TX26 probablemente representan:")
    print()
    print("OPCIÓN A: Precio limpio (sin cupón corrido)")
    print(f"  Si precio_mercado 1153.50 NO incluye cupón corrido")
    print(f"  Entonces precio sucio = 1153.50 + cupón_corrido")
    print()
    
    print("OPCIÓN B: El CER real es mucho menor")
    print(f"  CER implícito del precio: {cer_implicito:,.2f}")
    print(f"  Esto implica una inflación mucho menor")
    print()
    
    print("OPCIÓN C: El VN no es 100")
    print(f"  Si VN real = {precio_mercado / (cer_valuacion / cer_base):.2f}")
    print()


if __name__ == '__main__':
    main()
