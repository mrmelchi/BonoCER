"""
Generador de Reportes
Crea informes en PDF y Excel con resumen de cartera y análisis.
"""

from datetime import date, datetime
from typing import List, Dict, Optional, Union
import pandas as pd
from pathlib import Path


class PortfolioReporter:
    """
    Generador de reportes de cartera de bonos.
    
    Genera reportes completos con:
    - Resumen de posiciones
    - Flujos de caja proyectados
    - Análisis de sensibilidad
    - Gráficos y visualizaciones
    """
    
    def __init__(self):
        """Inicializa el generador de reportes."""
        self.positions: List[Dict] = []
        self.valuation_date = date.today()
    
    def add_position(
        self,
        bond_name: str,
        bond,
        quantity: float,
        purchase_price: float,
        purchase_date: date,
        market_provider,
        current_market_price: Optional[float] = None
    ):
        """
        Agrega una posición a la cartera.
        
        Args:
            bond_name: Nombre identificador del bono
            bond: Instancia del bono
            quantity: Cantidad de bonos (valor nominal total)
            purchase_price: Precio de compra (por unidad de nominal)
            purchase_date: Fecha de compra
            market_provider: MarketProvider para valorización
            current_market_price: Precio de mercado actual (opcional)
        """
        # Generar flujos de caja
        cash_flows = bond.generate_cash_flows(market_provider, self.valuation_date)
        
        # Calcular métricas
        total_investment = quantity * purchase_price
        
        if not cash_flows.empty:
            total_cash_flows = (cash_flows['total'] * quantity / bond.nominal).sum()
            
            # Duration y yield
            from . import math_engine
            dates = [self.valuation_date] + cash_flows['date'].tolist()
            amounts = [-total_investment] + (cash_flows['total'] * quantity / bond.nominal).tolist()
            
            try:
                ytm = math_engine.xirr(amounts, dates)
            except:
                ytm = None
        else:
            total_cash_flows = 0
            ytm = None
        
        # Valor de mercado
        if current_market_price is not None:
            market_value = quantity * current_market_price
            pnl = market_value - total_investment
            pnl_pct = (pnl / total_investment) if total_investment > 0 else 0
        else:
            market_value = None
            pnl = None
            pnl_pct = None
        
        position = {
            'bond_name': bond_name,
            'bond': bond,
            'quantity': quantity,
            'purchase_price': purchase_price,
            'purchase_date': purchase_date,
            'total_investment': total_investment,
            'current_market_price': current_market_price,
            'market_value': market_value,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'ytm': ytm,
            'cash_flows': cash_flows,
            'total_future_cash_flows': total_cash_flows
        }
        
        self.positions.append(position)
    
    def generate_summary_df(self) -> pd.DataFrame:
        """
        Genera DataFrame con resumen de todas las posiciones.
        
        Returns:
            DataFrame con resumen de cartera
        """
        summary = []
        
        for pos in self.positions:
            summary.append({
                'Bono': pos['bond_name'],
                'Cantidad (VN)': pos['quantity'],
                'Precio Compra': pos['purchase_price'],
                'Inversión Total': pos['total_investment'],
                'Precio Mercado': pos['current_market_price'],
                'Valor Mercado': pos['market_value'],
                'Ganancia/Pérdida': pos['pnl'],
                'Retorno %': pos['pnl_pct'],
                'TIR': pos['ytm'],
                'Flujos Futuros': pos['total_future_cash_flows']
            })
        
        return pd.DataFrame(summary)
    
    def generate_cash_flow_schedule(self) -> pd.DataFrame:
        """
        Genera cronograma consolidado de flujos de caja de toda la cartera.
        
        Returns:
            DataFrame con flujos por fecha
        """
        all_flows = []
        
        for pos in self.positions:
            if not pos['cash_flows'].empty:
                flows = pos['cash_flows'].copy()
                flows['bond_name'] = pos['bond_name']
                flows['amount_scaled'] = flows['total'] * pos['quantity'] / pos['bond'].nominal
                all_flows.append(flows[['date', 'bond_name', 'amount_scaled']])
        
        if not all_flows:
            return pd.DataFrame(columns=['date', 'bond_name', 'amount'])
        
        combined = pd.concat(all_flows, ignore_index=True)
        combined = combined.rename(columns={'amount_scaled': 'amount'})
        
        # Pivot para ver por bono
        pivot = combined.pivot_table(
            index='date',
            columns='bond_name',
            values='amount',
            aggfunc='sum',
            fill_value=0
        )
        
        pivot['Total'] = pivot.sum(axis=1)
        
        return pivot.reset_index()
    
    def export_to_excel(self, filename: str):
        """
        Exporta reporte completo a Excel con múltiples hojas.
        
        Args:
            filename: Nombre del archivo Excel de salida
        """
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja 1: Resumen de Cartera
            summary_df = self.generate_summary_df()
            summary_df.to_excel(writer, sheet_name='Resumen Cartera', index=False)
            
            # Hoja 2: Flujos de Caja Consolidados
            cash_flow_df = self.generate_cash_flow_schedule()
            cash_flow_df.to_excel(writer, sheet_name='Flujos de Caja', index=False)
            
            # Hoja 3+: Detalle por posición
            for i, pos in enumerate(self.positions, 1):
                if not pos['cash_flows'].empty:
                    detail_df = pos['cash_flows'].copy()
                    detail_df['amount_scaled'] = detail_df['total'] * pos['quantity'] / pos['bond'].nominal
                    
                    # Limpiar nombre para Excel (sin caracteres inválidos: / \ * ? : [ ])
                    clean_name = pos['bond_name'][:25]
                    for char in ['/', '\\', '*', '?', ':', '[', ']']:
                        clean_name = clean_name.replace(char, '-')
                    
                    sheet_name = f"Detalle {clean_name}"
                    detail_df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        print(f"[OK] Reporte Excel generado: {filename}")
    
    def export_to_pdf(self, filename: str):
        """
        Exporta reporte a PDF con formato profesional.
        
        Args:
            filename: Nombre del archivo PDF de salida
        """
        try:
            from reportlab.lib.pagesizes import A4, landscape  # type: ignore
            from reportlab.lib import colors  # type: ignore
            from reportlab.lib.units import inch  # type: ignore
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak  # type: ignore
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # type: ignore
            from reportlab.lib.enums import TA_CENTER, TA_LEFT  # type: ignore
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Título
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=24,
                textColor=colors.HexColor('#1a237e'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            story.append(Paragraph("Reporte de Cartera de Bonos", title_style))
            story.append(Paragraph(f"Fecha de Valuación: {self.valuation_date.strftime('%d/%m/%Y')}", styles['Normal']))
            story.append(Spacer(1, 0.3*inch))
            
            # Resumen de Cartera
            story.append(Paragraph("Resumen de Posiciones", styles['Heading1']))
            summary_df = self.generate_summary_df()
            
            # Preparar datos para tabla
            table_data = [summary_df.columns.tolist()] + summary_df.values.tolist()
            
            # Formatear números
            for i in range(1, len(table_data)):
                for j in range(len(table_data[i])):
                    val = table_data[i][j]
                    if isinstance(val, float):
                        if j in [2, 3, 5, 6]:  # Precios y montos
                            table_data[i][j] = f"${val:,.2f}"
                        elif j in [7, 8]:  # Porcentajes
                            if val is not None:
                                table_data[i][j] = f"{val:.2%}"
            
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            story.append(PageBreak())
            
            # Flujos de Caja
            story.append(Paragraph("Cronograma de Flujos de Caja", styles['Heading1']))
            cash_flow_df = self.generate_cash_flow_schedule()
            
            if not cash_flow_df.empty:
                cf_data = [cash_flow_df.columns.tolist()] + cash_flow_df.head(20).values.tolist()
                
                # Formatear fechas y montos
                for i in range(1, len(cf_data)):
                    cf_data[i][0] = cf_data[i][0].strftime('%d/%m/%Y') if isinstance(cf_data[i][0], date) else str(cf_data[i][0])
                    for j in range(1, len(cf_data[i])):
                        if isinstance(cf_data[i][j], (int, float)):
                            cf_data[i][j] = f"${cf_data[i][j]:,.2f}"
                
                cf_table = Table(cf_data)
                cf_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(cf_table)
            
            # Construir PDF
            doc.build(story)
            
            print(f"[OK] Reporte PDF generado: {filename}")
            
        except ImportError:
            print("AVISO: reportlab no está instalado.")
            print("Instala con: pip install reportlab")
            print("Generando reporte en formato de texto...")
            
            # Fallback a texto plano
            self._export_to_text(filename.replace('.pdf', '.txt'))
    
    def _export_to_text(self, filename: str):
        """Exporta reporte a texto plano (fallback)."""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("REPORTE DE CARTERA DE BONOS\n")
            f.write(f"Fecha de Valuación: {self.valuation_date}\n")
            f.write("=" * 80 + "\n\n")
            
            # Resumen
            f.write("RESUMEN DE POSICIONES\n")
            f.write("-" * 80 + "\n")
            summary_df = self.generate_summary_df()
            f.write(summary_df.to_string(index=False))
            f.write("\n\n")
            
            # Flujos
            f.write("CRONOGRAMA DE FLUJOS DE CAJA\n")
            f.write("-" * 80 + "\n")
            cash_flow_df = self.generate_cash_flow_schedule()
            f.write(cash_flow_df.head(30).to_string(index=False))
            f.write("\n")
        
        print(f"[OK] Reporte de texto generado: {filename}")
