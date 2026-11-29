"""Build the pages the way the Streamlit app serves them (data inlined), without starting Streamlit.

    from streamlit_pages import build; html = build("index.html")
"""
import json, os, pathlib, re, types

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build(name, root=ROOT):
    src = (ROOT / "streamlit_app.py").read_text(encoding="utf-8")
    start = src.index("# data-source helpers begin")
    end = src.index("def show(")
    os.environ.setdefault("WE_DATA_URL", "")   # the checked-in copies: the smoke test must not depend on the network
    ns = {"st": types.SimpleNamespace(cache_data=lambda **kw: (lambda f: f)), "json": json, "re": re, "os": os, "HERE": pathlib.Path(root)}
    exec(src[start:end], ns)
    return ns["page"](name)
