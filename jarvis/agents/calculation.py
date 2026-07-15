from __future__ import annotations

import logging
import ast
import operator
from typing import Any

from jarvis.agents.base import BaseAgent

logger = logging.getLogger("jarvis.agents")

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class CalculationAgent(BaseAgent):
    name = "calculation"
    description = "Performs mathematical calculations"

    def _safe_eval(self, expression: str) -> tuple[bool, Any]:
        try:
            tree = ast.parse(expression.strip(), mode="eval")
            return True, self._eval_node(tree.body)
        except SyntaxError:
            return False, "Invalid syntax in expression"
        except ZeroDivisionError:
            return False, "Division by zero"
        except TypeError as e:
            return False, f"Type error: {e}"
        except Exception as e:
            return False, f"Calculation error: {e}"

    def _eval_node(self, node: ast.AST) -> Any:
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.UnaryOp):
            op_func = SAFE_OPERATORS.get(type(node.op))
            if not op_func:
                raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
            return op_func(self._eval_node(node.operand))
        elif isinstance(node, ast.BinOp):
            op_func = SAFE_OPERATORS.get(type(node.op))
            if not op_func:
                raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
            return op_func(self._eval_node(node.left), self._eval_node(node.right))
        else:
            raise ValueError(f"Unsupported expression: {type(node).__name__}")

    async def calculate(self, expression: str) -> dict[str, Any]:
        success, result = self._safe_eval(expression)
        if success:
            return {
                "success": True,
                "expression": expression,
                "result": result,
            }
        return {
            "success": False,
            "expression": expression,
            "error": str(result),
        }

    async def convert_currency(
        self, amount: float, from_currency: str, to_currency: str
    ) -> dict[str, Any]:
        try:
            import httpx
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
                )
                response.raise_for_status()
                data = response.json()
                rate = data["rates"].get(to_currency.upper())
                if rate is None:
                    return {"error": f"Currency {to_currency} not found"}
                converted = amount * rate
                return {
                    "success": True,
                    "amount": amount,
                    "from": from_currency.upper(),
                    "to": to_currency.upper(),
                    "rate": rate,
                    "result": round(converted, 2),
                }
        except Exception as e:
            logger.error("Currency conversion failed: %s", e)
            return {"error": f"Currency conversion failed: {e}"}

    async def run(self, **kwargs: Any) -> dict[str, Any]:
        expression = kwargs.get("expression", kwargs.get("input", ""))
        if not expression:
            return {"error": "No expression provided"}
        return await self.calculate(expression)

    def get_capabilities(self) -> list[str]:
        return ["calculate", "math", "currency"]
