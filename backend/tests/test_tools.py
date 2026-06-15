from app.tools.file_tools import write_file, read_file, search_files
from app.tools.ast_tools import extract_functions_and_classes
from app.tools.embedding import EmbeddingStore


def test_file_tools(tmp_path):
    p = tmp_path / "sub"
    p.mkdir()
    fp = p / "test.txt"
    write_file(str(fp), "hello world")
    assert read_file(str(fp)).strip() == "hello world"
    found = search_files(str(tmp_path), exts=[".txt"])
    assert any(str(fp) in f for f in found)


def test_ast_tools():
    src = """
def foo():
    pass

class Bar:
    def method(self):
        pass
"""
    res = extract_functions_and_classes(src)
    assert any(f["name"] == "foo" for f in res["functions"])
    assert any(c["name"] == "Bar" for c in res["classes"])


def test_embedding_store(tmp_path):
    storage = tmp_path / "emb.json"
    store = EmbeddingStore(str(storage))
    store.index("a.txt", "hello world")
    store.index("b.txt", "another document about cats")
    results = store.query("cats", top_k=2)
    # results returns tuples of (path, score)
    assert isinstance(results, list)


def test_workspace_manager(tmp_path):
    # create a dummy project
    proj = tmp_path / "project"
    proj.mkdir()
    pfile = proj / "app.py"
    pfile.write_text('print("hello")')
    data_dir = tmp_path / "data"
    from app.services.workspace_manager import WorkspaceManager

    wm = WorkspaceManager(str(data_dir))
    meta = wm.create_workspace(str(proj))
    ws_id = meta.get("workspace_id")
    assert ws_id is not None
    ws_path = data_dir / "workspaces" / ws_id
    assert (ws_path / "workspace.json").exists()
    snap = wm.snapshot(ws_id)
    assert "snapshot" in snap
    snaps = wm.list_snapshots(ws_id)
    assert isinstance(snaps, list)
