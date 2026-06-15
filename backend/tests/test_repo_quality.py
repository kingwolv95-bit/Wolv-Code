from app.services.repo_quality import RepoQuality
import os


def test_repo_quality_runs_on_repo():
    root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    rq = RepoQuality(root)
    res = rq.suggestions()
    assert isinstance(res, dict)
    assert "suggestions" in res
    assert "todos" in res
