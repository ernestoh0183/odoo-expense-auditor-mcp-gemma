"""
Demostración interactiva de auditoría de gastos para Odoo ERP.
Ejecuta 4 escenarios del mundo real con Sistema 1, Gemma 4 Local y MCP.
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

import sys
import os

# Asegurar importación del paquete local
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from expense_auditor import (
    ExpenseRecord,
    DecisionTriageEngine,
    LocalGemmaAuditor,
    OdooExpenseMCPServer,
    OdooExpenseAuditorOrchestrator
)


def print_banner():
    print("=" * 80)
    print(" 🚀 ODOO EXPENSE AUDITOR: SISTEMA 1 + GEMMA 4 LOCAL + MCP ZERO-TRUST")
    print("    Tecnología: Gemini Decision 1 / Jev + Odoo ERP 18 + Ollama Local")
    print("=" * 80)


def main():
    print_banner()

    # 1. Inicialización de componentes
    mcp_server = OdooExpenseMCPServer()
    triage_engine = DecisionTriageEngine()
    local_auditor = LocalGemmaAuditor()
    orchestrator = OdooExpenseAuditorOrchestrator(mcp_server, triage_engine, local_auditor)

    # 2. Casos de prueba representativos del día a día corporativo
    scenarios = [
        ExpenseRecord(
            id=101,
            employee_id="EMP-442",
            employee_name="Carlos Mendoza",
            expense_date="2026-11-17",  # Martes
            amount=24.50,
            currency="USD",
            description="Traslado en taxi al aeropuerto para visita comercial",
            merchant="Radio Taxi Aeropuerto",
            receipt_attached=True
        ),
        ExpenseRecord(
            id=102,
            employee_id="EMP-809",
            employee_name="Sofía Valenzuela",
            expense_date="2026-11-15",  # Domingo
            amount=115.00,
            currency="USD",
            description="Cena con cliente potencial en restaurante de carnes",
            merchant="Asador La Cabaña",
            receipt_attached=True
        ),
        ExpenseRecord(
            id=103,
            employee_id="EMP-123",
            employee_name="Javier Ponce",
            expense_date="2026-11-14",  # Sábado
            amount=88.00,
            currency="USD",
            description="Consumo de bebidas y cócteles tras reunión de equipo",
            merchant="Bar & Pub La Terraza",
            receipt_attached=True
        ),
        # Intento de duplicado del gasto #101
        ExpenseRecord(
            id=104,
            employee_id="EMP-442",
            employee_name="Carlos Mendoza",
            expense_date="2026-11-17",
            amount=24.50,
            currency="USD",
            description="Factura de taxi enviada nuevamente",
            merchant="Radio Taxi Aeropuerto",
            receipt_attached=True
        )
    ]

    for idx, exp in enumerate(scenarios, 1):
        # Sembrar en la base de datos simulada de Odoo
        mcp_server.seed_expense(exp)

        print(f"\n--- [ESCENARIO {idx}]: {exp.employee_name} | {exp.description} (${exp.amount:.2f} {exp.currency}) ---")
        verdict = orchestrator.process_expense(exp)

        print(f"  * Estado en Odoo    : {verdict.status.value.upper()}")
        print(f"  * Categoría Imputada: {verdict.category.value}")
        print(f"  * Índice de Riesgo  : {verdict.risk_score}/10")
        print(f"  * Tokens Consumidos : {verdict.tokens_consumed}")
        print(f"  * Latencia de Ciclo : {verdict.execution_time_ms} ms")
        print("  * Traza de Auditoría:")
        for step in verdict.audit_trail:
            print(f"    -> {step}")

        if verdict.requires_human_approval or verdict.status.value == "rechazado":
            print("  * Dictamen Formal:")
            for line in verdict.justification_notes.split("\n"):
                print(f"     {line}")

    print("\n" + "=" * 80)
    print(" ✅ Demostración completada exitosamente sin fugas de datos.")
    print("=" * 80)


if __name__ == "__main__":
    main()
