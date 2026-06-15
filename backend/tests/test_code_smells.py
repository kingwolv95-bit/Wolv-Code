from app.services.code_smells import CodeSmells
import os


def test_code_smells_runs():
    root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    cs = CodeSmells(root)
    res = cs.suggestions()
    assert isinstance(res, dict)
    assert "suggestions" in res
