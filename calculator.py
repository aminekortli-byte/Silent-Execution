"""Évaluation sûre d'une expression (sans eval)."""
import ast
import operator

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}


def _walk(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_walk(node.left), _walk(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _walk(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    raise ValueError("Expression non autorisée")


def calculate(expression):
    try:
        return format(_walk(ast.parse(expression, mode="eval").body), ".12g")
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError, RecursionError):
        return "Erreur"
