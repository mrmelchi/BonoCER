#!/usr/bin/env python
"""
CLI (Command Line Interface) para NIIF Valuation Package.

Uso:
    python niif_cli.py valuar --bond-type fixed --nominal 100000 --rate 0.15
    python niif_cli.py reportar --cartera cartera.json --output reporte.xlsx
    python niif_cli.py api --source bcra --serie CER --days 30
"""

import argparse
import sys
import json
from datetime import date, timedelta
from pathlib import Path


def comando_valuar(args):
    """Valúa un bono según parámetros."""
    from niif_valuation import CalendarManager, MarketProvider, FixedRateBond
    
    print(f"\n{'='*60}")
    print(f"VALUACIÓN DE BONO - {args.bond_type.upper()}")
    print(f"{'='*60}\n")
    
    # Crear calendario y datos de mercado
    calendar = CalendarManager()
    market = MarketProvider(calendar_manager=calendar)
    
    # Crear bono según tipo
    if args.bond_type == 'fixed':
        bono = FixedRateBond(
            nominal=args.nominal,
            issue_date=args.issue_date,
            maturity_date=args.maturity_date,
            coupon_rate=args.rate,
            payment_frequency=args.frequency,
            calendar_manager=calendar
        )
    else:
        print(f"Error: Tipo de bono '{args.bond_type}' no soportado aún")
        return
    
    print(f"Bono: {args.bond_type.upper()}")
    print(f"Nominal: ${args.nominal:,.0f}")
    print(f"Tasa: {args.rate:.2%}")
    print(f"Emisión: {args.issue_date}")
    print(f"Vencimiento: {args.maturity_date}")
    print(f"Frecuencia: {args.frequency}\n")
    
    # Generar flujos
    val_date = args.valuation_date or date.today().isoformat()
    cash_flows = bono.generate_cash_flows(market, val_date)
    
    print(f"Flujos de caja desde {val_date}:")
    print(f"{'-'*60}")
    print(cash_flows[['date', 'coupon', 'principal', 'total']].to_string(index=False))
    print(f"{'-'*60}")
    print(f"Total: ${cash_flows['total'].sum():,.2f}\n")


def comando_reportar(args):
    """Genera reporte de cartera."""
    from niif_valuation import PortfolioReporter
    
    print(f"\n{'='*60}")
    print(f"GENERADOR DE REPORTES")
    print(f"{'='*60}\n")
    
    if not Path(args.cartera).exists():
        print(f"Error: Archivo de cartera '{args.cartera}' no encontrado")
        return
    
    # Cargar configuración de cartera (implementación simplificada)
    print(f"Cargando cartera desde: {args.cartera}")
    print("Generando reporte...\n")
    
    # TODO: Implementar carga desde JSON
    print("[INFO] Funcionalidad en desarrollo")
    print("       Por ahora, usa los ejemplos Python directamente\n")


def comando_api(args):
    """Descarga datos desde APIs."""
    from niif_valuation import APIMarketProvider
    from datetime import date, timedelta
    
    print(f"\n{'='*60}")
    print(f"DESCARGA DE DATOS - {args.source.upper()}")
    print(f"{'='*60}\n")
    
    api = APIMarketProvider(use_real_api=True)
    
    end_date = date.today()
    start_date = end_date - timedelta(days=args.days)
    
    if args.source == 'bcra':
        if args.serie == 'CER':
            print(f"Descargando CER (últimos {args.days} días)...")
            data = api.load_cer_from_bcra(start_date, end_date)
        elif args.serie == 'USD':
            print(f"Descargando USD Oficial (últimos {args.days} días)...")
            data = api.load_usd_from_bcra(start_date, end_date)
        else:
            print(f"Error: Serie '{args.serie}' no válida. Use: CER o USD")
            return
        
        print(f"\nÚltimos valores:")
        print(data.tail(10).to_string(index=False))
        
        if args.output:
            data.to_csv(args.output, index=False)
            print(f"\n[OK] Datos guardados en: {args.output}")
    
    else:
        print(f"Error: Fuente '{args.source}' no soportada. Use: bcra")


def comando_config(args):
    """Gestiona configuración."""
    from niif_valuation.config import get_config
    
    config = get_config()
    
    if args.show:
        print(f"\n{'='*60}")
        print("CONFIGURACIÓN ACTUAL")
        print(f"{'='*60}\n")
        print(json.dumps(config.all, indent=2, ensure_ascii=False))
        print()
    
    elif args.reset:
        config.reset()
        print("[OK] Configuración restaurada a valores por defecto")
    
    elif args.export:
        config.save_to_file(args.export)
        print(f"[OK] Configuración exportada a: {args.export}")


def main():
    """Punto de entrada principal del CLI."""
    parser = argparse.ArgumentParser(
        description='NIIF Valuation - Herramienta de línea de comandos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  # Valuar un bono
  python niif_cli.py valuar --bond-type fixed --nominal 100000 --rate 0.15
  
  # Descargar datos de CER
  python niif_cli.py api --source bcra --serie CER --days 30
  
  # Ver configuración
  python niif_cli.py config --show
        """
    )
    
    subparsers = parser.add_subparsers(dest='comando', help='Comando a ejecutar')
    
    # Comando: valuar
    parser_valuar = subparsers.add_parser('valuar', help='Valuar un bono')
    parser_valuar.add_argument('--bond-type', required=True, 
                              choices=['fixed', 'cer', 'dual'],
                              help='Tipo de bono')
    parser_valuar.add_argument('--nominal', type=float, required=True,
                              help='Valor nominal')
    parser_valuar.add_argument('--rate', type=float, required=True,
                              help='Tasa de cupón (decimal, ej: 0.15 para 15%%)')
    parser_valuar.add_argument('--issue-date', required=True,
                              help='Fecha de emisión (YYYY-MM-DD)')
    parser_valuar.add_argument('--maturity-date', required=True,
                              help='Fecha de vencimiento (YYYY-MM-DD)')
    parser_valuar.add_argument('--frequency', default='semiannual',
                              choices=['monthly', 'quarterly', 'semiannual', 'annual'],
                              help='Frecuencia de pago')
    parser_valuar.add_argument('--valuation-date',
                              help='Fecha de valuación (YYYY-MM-DD, default: hoy)')
    
    # Comando: reportar
    parser_reportar = subparsers.add_parser('reportar', help='Generar reporte de cartera')
    parser_reportar.add_argument('--cartera', required=True,
                                help='Archivo JSON con definición de cartera')
    parser_reportar.add_argument('--output', default='reporte.xlsx',
                                help='Archivo de salida')
    parser_reportar.add_argument('--format', choices=['excel', 'pdf', 'both'],
                                default='excel',
                                help='Formato de reporte')
    
    # Comando: api
    parser_api = subparsers.add_parser('api', help='Descargar datos desde APIs')
    parser_api.add_argument('--source', required=True,
                           choices=['bcra', 'yahoo'],
                           help='Fuente de datos')
    parser_api.add_argument('--serie',
                           help='Serie a descargar (CER, USD para BCRA)')
    parser_api.add_argument('--ticker',
                           help='Ticker para Yahoo Finance')
    parser_api.add_argument('--days', type=int, default=365,
                           help='Días de histórico (default: 365)')
    parser_api.add_argument('--output',
                           help='Archivo CSV de salida')
    
    # Comando: config
    parser_config = subparsers.add_parser('config', help='Gestionar configuración')
    parser_config.add_argument('--show', action='store_true',
                              help='Mostrar configuración actual')
    parser_config.add_argument('--reset', action='store_true',
                              help='Restaurar configuración por defecto')
    parser_config.add_argument('--export',
                              help='Exportar configuración a archivo')
    
    # Parsear argumentos
    args = parser.parse_args()
    
    if not args.comando:
        parser.print_help()
        return 1
    
    try:
        # Ejecutar comando
        if args.comando == 'valuar':
            comando_valuar(args)
        elif args.comando == 'reportar':
            comando_reportar(args)
        elif args.comando == 'api':
            comando_api(args)
        elif args.comando == 'config':
            comando_config(args)
        else:
            print(f"Error: Comando '{args.comando}' no reconocido")
            return 1
        
        return 0
    
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
