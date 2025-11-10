
"""Orçamento de Aluguel - Implementação em Python (Orientada a Objetos)

Como usar:
- Importe BudgetGenerator e use o método generate_budget(...) para criar um orçamento.
- Exemplo (executável como script): python3 main.py
- Gera um CSV de exemplo em budget_sample.csv

Requisitos implementados (resumo):
- Tipos: Apartamento (R$700/1Q), Casa (R$900/1Q), Estúdio (R$1200 fixo)
- Acrescenta para 2 quartos: apt +R$200, casa +R$250
- Vaga garagem: apt/casa +R$300
- Estúdio: 2 vagas por R$250; vagas adicionais R$60 cada
- Contrato imobiliário: R$2000 parcelável em até 5x
- Desconto de 5% para apartamentos sem crianças
- Geração de CSV com 12 meses, mostrando aluguel mensal, parcela do contrato (se houver), pagamento total por mês
"""

from dataclasses import dataclass
from typing import Optional, List, Dict
from decimal import Decimal, ROUND_HALF_UP

CONTRACT_TOTAL = Decimal('2000.00')

@dataclass
class PropertySelection:
    tipo: str  # 'apartamento', 'casa' ou 'estudio'
    quartos: int = 1
    vaga_garagem: int = 0
    possui_criancas: Optional[bool] = None  # None if unknown, True/False if known
    contrato_parcelas: int = 0  # quantas parcelas do contrato (0 = não parcelado, >0 até 5)

class BudgetGenerator:
    def __init__(self):
        pass

    def base_rent(self, tipo: str) -> Decimal:
        tipo = tipo.lower()
        if tipo == 'apartamento':
            return Decimal('700.00')
        if tipo == 'casa':
            return Decimal('900.00')
        if tipo == 'estudio':
            return Decimal('1200.00')
        raise ValueError('Tipo desconhecido')

    def compute_monthly_rent(self, sel: PropertySelection) -> Decimal:
        rent = self.base_rent(sel.tipo)
        # bedroom adjustments
        if sel.tipo.lower() == 'apartamento' and sel.quartos == 2:
            rent += Decimal('200.00')
        if sel.tipo.lower() == 'casa' and sel.quartos == 2:
            rent += Decimal('250.00')
        # garage / parking
        if sel.tipo.lower() in ('apartamento', 'casa'):
            if sel.vaga_garagem > 0:
                rent += Decimal('300.00')  # regardless of number of vagas, spec says value added is R$300
        elif sel.tipo.lower() == 'estudio':
            # In studios there's a package: 2 vagas = 250; additional vagas = 60 each
            if sel.vaga_garagem >= 2:
                rent += Decimal('250.00')
                extra = sel.vaga_garagem - 2
                if extra > 0:
                    rent += Decimal('60.00') * extra
            elif sel.vaga_garagem == 1:
                # If user wants 1 vaga only, interpret as proportional: add one extra vaga price = 60 (reasonable)
                rent += Decimal('60.00')
        # discount: apartments without children get 5% off
        if sel.tipo.lower() == 'apartamento' and sel.possui_criancas is False:
            rent = (rent * Decimal('0.95')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return rent.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def compute_contract_installment(self, parcelas: int) -> Decimal:
        if parcelas <= 0:
            return Decimal('0.00')
        if parcelas > 5:
            raise ValueError('Parcelas do contrato não podem exceder 5')
        return (CONTRACT_TOTAL / Decimal(parcelas)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def generate_12_months_csv(self, sel: PropertySelection, csv_path: str):
        monthly_rent = self.compute_monthly_rent(sel)
        contract_inst = self.compute_contract_installment(sel.contrato_parcelas)
        # installments apply only to the first N months (parcelas), thereafter 0
        rows = []
        for m in range(1, 13):
            inst = contract_inst if m <= sel.contrato_parcelas else Decimal('0.00')
            total = (monthly_rent + inst).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            rows.append({
                'month': m,
                'monthly_rent': f'{monthly_rent:.2f}',
                'contract_installment': f'{inst:.2f}',
                'total_monthly_payment': f'{total:.2f}'
            })
        # write CSV
        import csv
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['month','monthly_rent','contract_installment','total_monthly_payment'])
            writer.writeheader()
            for r in rows:
                writer.writerow(r)
        return csv_path

if __name__ == '__main__':
    # Exemplo de uso e geração de CSV de amostra
    sel = PropertySelection(tipo='apartamento', quartos=2, vaga_garagem=1, possui_criancas=False, contrato_parcelas=3)
    gen = BudgetGenerator()
    csv_file = gen.generate_12_months_csv(sel, 'budget_sample.csv')
    print('CSV de amostra gerado:', csv_file)
