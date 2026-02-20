class ExecutionEngine:
    def place_order(self, instruction):
        return {"order_id": "SIM123", "status": "PLACED"}

    def confirm_fill(self, order_id):
        return {"filled": True, "pnl": 1.2}
