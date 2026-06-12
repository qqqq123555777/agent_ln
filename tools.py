import ast
import operator


class CalculatorTool:
    name = "calculator"
    description = "Calculate a basic math expression. Supports +, -, *, /, //, %, **, and parentheses."

    def run(self, tool_input):
        try:
            value = safe_eval_math(tool_input)
        except Exception as exc:
            return f"Calculator error: {exc}"
        return str(value)


def safe_eval_math(expression):
    tree = ast.parse(expression, mode="eval")
    return _eval_node(tree.body)


def _eval_node(node):
    binary_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }
    unary_ops = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in binary_ops:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        return binary_ops[op_type](_eval_node(node.left), _eval_node(node.right))

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in unary_ops:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        return unary_ops[op_type](_eval_node(node.operand))

    raise ValueError("Only basic numeric expressions are allowed.")
