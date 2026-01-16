"""
Módulo de Costo Amortizado (NIIF 9)
Genera cronogramas de amortización con ajustes de FX/inflación segregados.
"""

from datetime import date, datetime
from typing import Optional, Union, Dict, Literal
import pandas as pd
import numpy as np
from .instruments import Bond, FixedRateBond, InflationLinkedBond, DollarLinkedBond, DualBond
from .market_data import MarketProvider
from . import math_engine


class AmortizationSchedule:
    """
    Genera cronograma de amortización NIIF 9 con soporte multi-moneda.
    
    Conceptos clave de NIIF 9:
    - Calcular Tasa de Interés Efectiva (TIE/EIR) en reconocimiento inicial
    - Separar ingresos por intereses de ajustes FX/inflación
    - Rastrear saldos en moneda original y funcional
    """
    
    def __init__(
        self,
        bond: Bond,
        market_provider: MarketProvider,
        purchase_date: Union[date, datetime, str],
        purchase_price: float,
        transaction_costs: float = 0.0,
        functional_currency: str = 'ARS'
    ):
        """
        Inicializa cronograma de amortización.
        
        Args:
            bond: Instancia de instrumento Bond
            market_provider: MarketProvider para valores de índices
            purchase_date: Fecha de compra
            purchase_price: Precio pagado (en moneda del bono, típicamente como % del nominal)
            transaction_costs: Costos de transacción directos a ser amortizados
            functional_currency: Moneda funcional para contabilidad (ej: 'ARS')
        """
        self.bond = bond
        self.market_provider = market_provider
        self.purchase_date = self._normalize_date(purchase_date)
        self.purchase_price = purchase_price
        self.transaction_costs = transaction_costs
        self.functional_currency = functional_currency
        
        # Calcular monto en libros inicial
        self.initial_carrying_amount = purchase_price + transaction_costs
        
        # Calcular Tasa de Interés Efectiva
        self.eir = None
        self._calculate_eir()
        
        # Almacenar tabla de amortización
        self._amortization_table = None
    
    def _normalize_date(self, dt: Union[date, datetime, str]) -> date:
        """Convierte varios formatos de fecha a objeto date."""
        if isinstance(dt, date):
            return dt
        elif isinstance(dt, datetime):
            return dt.date()
        elif isinstance(dt, str):
            return datetime.strptime(dt, '%Y-%m-%d').date()
        else:
            raise ValueError(f"Tipo de fecha no soportado: {type(dt)}")
    
    def _calculate_eir(self) -> None:
        """
        Calcula la Tasa de Interés Efectiva (TIE) en la compra.
        
        La TIE es la tasa que descuenta los flujos de caja futuros esperados
        al monto en libros inicial (precio de compra + costos de transacción).
        """
        # Generar flujos de caja desde fecha de compra
        cash_flows_df = self.bond.generate_cash_flows(
            self.market_provider,
            valuation_date=self.purchase_date
        )
        
        if cash_flows_df.empty:
            raise ValueError("No hay flujos de caja futuros disponibles desde la fecha de compra")
        
        # Preparar flujos de caja para cálculo de XIRR
        dates = [self.purchase_date] + cash_flows_df['date'].tolist()
        
        # La inversión inicial es negativa
        amounts = [-self.initial_carrying_amount] + cash_flows_df['total'].tolist()
        
        # Calcular TIE usando XIRR
        try:
            self.eir = math_engine.xirr(amounts, dates)
        except ValueError as e:
            raise ValueError(
                f"No se pudo calcular la TIE para el bono. "
                f"Purchase price: {self.purchase_price}, "
                f"Nominal: {self.bond.nominal}. Error: {str(e)}"
            ) from e
    
    def get_eir(self) -> float:
        """
        Obtiene la Tasa de Interés Efectiva.
        
        Returns:
            TIE como decimal (ej: 0.05 para 5%)
        """
        return self.eir
    
    def generate_schedule(self) -> pd.DataFrame:
        """
        Genera cronograma completo de amortización según NIIF 9.
        
        Returns:
            DataFrame con columnas:
            - period: Número de período
            - start_date: Fecha de inicio del período
            - end_date: Fecha de fin del período (fecha de pago)
            - balance_opening_original: Saldo de apertura en moneda original
            - balance_opening_functional: Saldo de apertura en moneda funcional
            - index_opening: Valor del índice de apertura (CER/USD)
            - index_closing: Valor del índice de cierre
            - index_ratio: Ratio de índice de cierre a apertura
            - interest_income: Interés calculado usando TIE
            - principal_adjustment: Ajuste al principal por cambios de índice
            - cash_flow_coupon: Cupón recibido
            - cash_flow_principal: Principal recibido
            - cash_flow_total: Flujo de caja total recibido
            - balance_closing_original: Saldo de cierre en moneda original
            - balance_closing_functional: Saldo de cierre en moneda funcional
            - amortization_discount_premium: Amortización de descuento/prima
        """
        if self._amortization_table is not None:
            return self._amortization_table.copy()
        
        # Generar flujos de caja
        cash_flows_df = self.bond.generate_cash_flows(
            self.market_provider,
            valuation_date=self.purchase_date
        )
        
        if cash_flows_df.empty:
            raise ValueError("No hay flujos de caja futuros disponibles")
        
        # Determinar tipo de bono para seguimiento de índices
        bond_type = self._get_bond_type()
        
        # Inicializar cronograma
        schedule = []
        
        # Saldo de apertura para el primer período
        balance_opening_functional = self.initial_carrying_amount
        
        # Obtener valor del índice de apertura si aplica
        if bond_type in ['inflation', 'dollar', 'dual']:
            index_opening = self._get_index_value(self.purchase_date, bond_type)
        else:
            index_opening = 1.0
        
        previous_date = self.purchase_date
        
        for idx, row in cash_flows_df.iterrows():
            payment_date = row['date']
            cash_flow_coupon = row['coupon']
            cash_flow_principal = row['principal']
            cash_flow_total = row['total']
            
            # Obtener valor del índice de cierre
            if bond_type in ['inflation', 'dollar', 'dual']:
                index_closing = self._get_index_value(payment_date, bond_type)
                index_ratio = index_closing / index_opening
            else:
                index_closing = 1.0
                index_ratio = 1.0
            
            # Calcular fracción de año para devengo de intereses
            year_frac = math_engine.year_fraction(
                previous_date,
                payment_date,
                basis=self.bond.day_count_basis
            )
            
            # Calcular ingreso por interés efectivo
            # Interés = Saldo de Apertura × TIE × Fracción de Año
            interest_income = balance_opening_functional * self.eir * year_frac
            
            # Calcular saldo antes del pago en moneda original
            # Para bonos indexados, el nominal "original" se ajusta por índice
            if bond_type == 'fixed':
                balance_opening_original = balance_opening_functional
                principal_adjustment = 0.0
            else:
                # Para bonos indexados: saldo de apertura en términos "originales"
                # El ajuste es el cambio debido al movimiento del índice
                balance_opening_original = balance_opening_functional
                
                # Ajuste de principal = (Cambio de Índice - 1) × Saldo de Apertura
                # Esto representa ganancia/pérdida FX o ajuste por inflación
                principal_adjustment = balance_opening_functional * (index_ratio - 1)
            
            # Saldo después de intereses y ajuste, antes del pago
            balance_before_payment = balance_opening_functional + interest_income + principal_adjustment
            
            # Saldo después del pago
            balance_closing_functional = balance_before_payment - cash_flow_total
            
            # Saldo de cierre en "moneda original" (para el próximo período)
            # Para bonos indexados, rastreamos el saldo en moneda funcional
            balance_closing_original = balance_closing_functional
            
            # Amortización de descuento/prima
            # Esta es la diferencia entre el cupón en efectivo recibido y el ingreso por interés
            amortization = cash_flow_coupon - interest_income
            
            # Agregar al cronograma
            schedule.append({
                'period': len(schedule) + 1,
                'start_date': previous_date,
                'end_date': payment_date,
                'days': (payment_date - previous_date).days,
                'year_fraction': year_frac,
                'balance_opening_original': balance_opening_original,
                'balance_opening_functional': balance_opening_functional,
                'index_opening': index_opening,
                'index_closing': index_closing,
                'index_ratio': index_ratio,
                'interest_income': interest_income,
                'principal_adjustment': principal_adjustment,
                'cash_flow_coupon': cash_flow_coupon,
                'cash_flow_principal': cash_flow_principal,
                'cash_flow_total': cash_flow_total,
                'amortization_discount_premium': amortization,
                'balance_closing_original': balance_closing_original,
                'balance_closing_functional': balance_closing_functional
            })
            
            # Actualizar para el próximo período
            balance_opening_functional = balance_closing_functional
            index_opening = index_closing
            previous_date = payment_date
        
        self._amortization_table = pd.DataFrame(schedule)
        return self._amortization_table.copy()
    
    def _get_bond_type(self) -> str:
        """Determina el tipo de bono para seguimiento de índices."""
        if isinstance(self.bond, FixedRateBond):
            return 'fixed'
        elif isinstance(self.bond, InflationLinkedBond):
            return 'inflation'
        elif isinstance(self.bond, DollarLinkedBond):
            return 'dollar'
        elif isinstance(self.bond, DualBond):
            return 'dual'
        else:
            return 'unknown'
    
    def _get_index_value(self, dt: date, bond_type: str) -> float:
        """
        Obtiene el valor de índice apropiado para una fecha.
        
        Args:
            dt: Fecha para obtener el índice
            bond_type: Tipo de bono
        
        Returns:
            Valor del índice
        """
        if bond_type == 'inflation':
            return self.market_provider.get_index_value(
                self.bond.index_name,
                dt,
                lag_days=self.bond.lag_days,
                lag_type=self.bond.lag_type
            )
        
        elif bond_type == 'dollar':
            return self.market_provider.get_index_value(
                self.bond.fx_index_name,
                dt,
                lag_days=self.bond.lag_days,
                lag_type=self.bond.lag_type
            )
        
        elif bond_type == 'dual':
            # Para bonos duales, necesitamos determinar qué índice fue seleccionado
            # Esto es complejo - usaremos un enfoque simplificado promediando ambos índices
            # En producción, necesitarías rastrear qué opción fue ejercida
            cer_value = self.market_provider.get_index_value(
                self.bond.cer_index_name,
                dt,
                lag_days=self.bond.cer_lag_days,
                lag_type=self.bond.cer_lag_type
            )
            usd_value = self.market_provider.get_index_value(
                self.bond.usd_index_name,
                dt,
                lag_days=self.bond.usd_lag_days,
                lag_type=self.bond.usd_lag_type
            )
            
            # Obtener valores base
            if self.bond.base_cer_value is None:
                base_cer = self.market_provider.get_index_value(
                    self.bond.cer_index_name,
                    self.bond.issue_date,
                    lag_days=self.bond.cer_lag_days,
                    lag_type=self.bond.cer_lag_type
                )
            else:
                base_cer = self.bond.base_cer_value
            
            if self.bond.base_usd_value is None:
                base_usd = self.market_provider.get_index_value(
                    self.bond.usd_index_name,
                    self.bond.issue_date,
                    lag_days=self.bond.usd_lag_days,
                    lag_type=self.bond.usd_lag_type
                )
            else:
                base_usd = self.bond.base_usd_value
            
            # Usar el ratio máximo (que determina el pago)
            cer_ratio = cer_value / base_cer
            usd_ratio = usd_value / base_usd
            
            # Retornar el valor indexado más alto
            return max(cer_value / base_cer, usd_value / base_usd)
        
        else:
            return 1.0
    
    def get_total_interest_income(self) -> float:
        """
        Obtiene el ingreso total por intereses durante la vida del bono.
        
        Returns:
            Ingreso total por intereses
        """
        if self._amortization_table is None:
            self.generate_schedule()
        
        return self._amortization_table['interest_income'].sum()
    
    def get_total_principal_adjustment(self) -> float:
        """
        Obtiene el ajuste total de principal (FX/inflación) durante la vida del bono.
        
        Returns:
            Ajuste total de principal
        """
        if self._amortization_table is None:
            self.generate_schedule()
        
        return self._amortization_table['principal_adjustment'].sum()
    
    def get_summary(self) -> Dict:
        """
        Obtiene estadísticas de resumen para el cronograma de amortización.
        
        Returns:
            Diccionario con estadísticas de resumen
        """
        if self._amortization_table is None:
            self.generate_schedule()
        
        total_cash_flows = self._amortization_table['cash_flow_total'].sum()
        total_interest = self._amortization_table['interest_income'].sum()
        total_adjustment = self._amortization_table['principal_adjustment'].sum()
        
        return {
            'initial_carrying_amount': self.initial_carrying_amount,
            'purchase_price': self.purchase_price,
            'transaction_costs': self.transaction_costs,
            'effective_interest_rate': self.eir,
            'total_cash_flows_received': total_cash_flows,
            'total_interest_income': total_interest,
            'total_principal_adjustment': total_adjustment,
            'total_return': total_cash_flows - self.initial_carrying_amount,
            'number_of_periods': len(self._amortization_table)
        }
    
    def get_accounting_entries(
        self,
        period: Optional[int] = None,
        account_structure: Optional[Dict[str, str]] = None
    ) -> pd.DataFrame:
        """
        Genera asientos contables para un período específico o todos los períodos.
        
        Args:
            period: Número de período (None para todos los períodos)
            account_structure: Diccionario que mapea tipos de asientos a códigos de cuenta
        
        Returns:
            DataFrame con asientos contables
        """
        if self._amortization_table is None:
            self.generate_schedule()
        
        # Estructura de cuentas por defecto
        if account_structure is None:
            account_structure = {
                'asset': '1.2.1 - Activo Financiero',
                'interest_income': '4.1.1 - Ingreso por Intereses',
                'fx_gain_loss': '4.2.1 - Ajuste FX/Inflación',
                'cash': '1.1.1 - Efectivo'
            }
        
        # Filtrar por período si se especifica
        if period is not None:
            df = self._amortization_table[self._amortization_table['period'] == period].copy()
        else:
            df = self._amortization_table.copy()
        
        entries = []
        
        for _, row in df.iterrows():
            period_num = row['period']
            end_date = row['end_date']
            
            # Asiento 1: Devengar ingreso por intereses
            if row['interest_income'] != 0:
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['asset'],
                    'description': f'Devengo de intereses - Período {period_num}',
                    'debit': row['interest_income'] if row['interest_income'] > 0 else 0,
                    'credit': -row['interest_income'] if row['interest_income'] < 0 else 0
                })
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['interest_income'],
                    'description': f'Devengo de intereses - Período {period_num}',
                    'debit': -row['interest_income'] if row['interest_income'] < 0 else 0,
                    'credit': row['interest_income'] if row['interest_income'] > 0 else 0
                })
            
            # Asiento 2: Ajuste de principal (FX/Inflación)
            if row['principal_adjustment'] != 0:
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['asset'],
                    'description': f'Ajuste de principal - Período {period_num}',
                    'debit': row['principal_adjustment'] if row['principal_adjustment'] > 0 else 0,
                    'credit': -row['principal_adjustment'] if row['principal_adjustment'] < 0 else 0
                })
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['fx_gain_loss'],
                    'description': f'Ajuste de principal - Período {period_num}',
                    'debit': -row['principal_adjustment'] if row['principal_adjustment'] < 0 else 0,
                    'credit': row['principal_adjustment'] if row['principal_adjustment'] > 0 else 0
                })
            
            # Asiento 3: Recepción de efectivo
            if row['cash_flow_total'] != 0:
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['cash'],
                    'description': f'Recepción de efectivo - Período {period_num}',
                    'debit': row['cash_flow_total'] if row['cash_flow_total'] > 0 else 0,
                    'credit': -row['cash_flow_total'] if row['cash_flow_total'] < 0 else 0
                })
                entries.append({
                    'period': period_num,
                    'date': end_date,
                    'account': account_structure['asset'],
                    'description': f'Recepción de efectivo - Período {period_num}',
                    'debit': -row['cash_flow_total'] if row['cash_flow_total'] < 0 else 0,
                    'credit': row['cash_flow_total'] if row['cash_flow_total'] > 0 else 0
                })
        
        return pd.DataFrame(entries)
    
    def export_to_excel(self, filename: str) -> None:
        """
        Exporta cronograma de amortización a Excel con múltiples hojas.
        
        Args:
            filename: Nombre del archivo de salida
        """
        if self._amortization_table is None:
            self.generate_schedule()
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Cronograma principal
            self._amortization_table.to_excel(
                writer,
                sheet_name='Cronograma Amortización',
                index=False
            )
            
            # Resumen
            summary_df = pd.DataFrame([self.get_summary()]).T
            summary_df.columns = ['Valor']
            summary_df.to_excel(writer, sheet_name='Resumen')
            
            # Asientos contables
            entries_df = self.get_accounting_entries()
            entries_df.to_excel(writer, sheet_name='Asientos Contables', index=False)
