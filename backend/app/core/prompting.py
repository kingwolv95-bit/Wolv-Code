import os
from typing import Dict, Any
from jinja2 import Template, Environment, FileSystemLoader

PROMPTS_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "prompts"))
env = Environment(loader=FileSystemLoader(PROMPTS_DIR))


def render_prompt(name: str, variables: Dict[str, Any]) -> str:
    """Render a prompt template using Jinja2. Falls back to .tpl file."""
    try:
        template = env.get_template(f"{name}.j2")
    except Exception:
        # Fallback to plain .tpl file
        tpl_path = os.path.join(PROMPTS_DIR, f"{name}.tpl")
        if not os.path.exists(tpl_path):
            return ""
        with open(tpl_path, "r", encoding="utf-8") as f:
            template = Template(f.read())
    # Truncate large context variables to avoid token explosion
    truncated = {}
    for k, v in variables.items():
        if isinstance(v, str) and len(v) > 4000:
            truncated[k] = v[:4000] + "... [truncated]"
        elif isinstance(v, list) and len(v) > 10:
            truncated[k] = v[:10]
        else:
            truncated[k] = v
    try:
        return template.render(**truncated)
    except Exception as e:
        print(f"Prompt rendering error: {e}")
        return str(truncated)