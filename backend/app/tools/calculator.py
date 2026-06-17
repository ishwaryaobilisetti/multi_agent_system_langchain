import math
import json
import re
from typing import ClassVar, Type
from pydantic import BaseModel, Field
from langchain_core.tools import BaseTool


class CalculatorInput(BaseModel):
    expression: str = Field(description="A mathematical expression to evaluate, e.g. '2 + 2', 'sqrt(144)', 'log10(100)'. "
                                        "Supports: +, -, *, /, **, %, //, sin, cos, tan, sqrt, log, log10, log2, abs, round, pi, e")


class CalculatorTool(BaseTool):
    name: str = "calculator"
    description: str = "Evaluate mathematical expressions. Use this for any numerical computation, data analysis, or math operations."
    args_schema: Type[BaseModel] = CalculatorInput

    SAFE_GLOBALS: ClassVar[dict] = {
        "abs": abs, "round": round, "int": int, "float": float,
        "min": min, "max": max, "sum": sum, "pow": pow,
        "pi": math.pi, "e": math.e,
    }

    SAFE_LOCALS: ClassVar[dict] = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "asin": math.asin, "acos": math.acos, "atan": math.atan,
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
        "log2": math.log2, "exp": math.exp, "factorial": math.factorial,
        "ceil": math.ceil, "floor": math.floor, "radians": math.radians,
        "degrees": math.degrees, "isnan": math.isnan,
    }

    def _run(self, expression: str) -> str:
        try:
            cleaned = expression.strip()
            cleaned = re.sub(r'[^\w\s\d+\-*/().,%^\[\]@ ]', '', cleaned)
            cleaned = cleaned.replace("^", "**")

            allowed = re.compile(r'^[\d\s+\-*/().,%^\[\]@a-zA-Z_]+$')
            if not allowed.match(cleaned):
                return json.dumps({"error": "Expression contains disallowed characters", "expression": expression})

            result = eval(cleaned, {"__builtins__": {}}, {**self.SAFE_GLOBALS, **self.SAFE_LOCALS})

            if isinstance(result, float) and (math.isnan(result) or math.isinf(result)):
                return json.dumps({"error": "Result is not a finite number", "expression": expression})

            formatted = f"{result:,.4f}" if isinstance(result, float) else str(result)
            return json.dumps({"expression": expression, "result": result, "formatted": formatted}, indent=2)

        except ZeroDivisionError:
            return json.dumps({"error": "Division by zero", "expression": expression})
        except SyntaxError as e:
            return json.dumps({"error": f"Invalid syntax: {str(e)}", "expression": expression})
        except NameError as e:
            return json.dumps({"error": f"Unknown function or variable: {str(e)}", "expression": expression})
        except Exception as e:
            return json.dumps({"error": f"Calculation error: {str(e)}", "expression": expression})
