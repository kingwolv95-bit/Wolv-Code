from app.services.state_graph import StateGraph, State


def test_state_graph_simple():
    sg = StateGraph()

    def s1(ctx):
        ctx["v"] = 1
        return {"ok": True}

    def s2(ctx):
        ctx["v"] = ctx.get("v", 0) + 2
        return {"ok": True}

    sg.add_state(State("start", s1), start=True)
    sg.add_state(State("next", s2))
    sg.states["start"].add_transition("next")
    res = sg.run({})
    assert res.get("v") == 3
    assert res.get("_steps") >= 1
