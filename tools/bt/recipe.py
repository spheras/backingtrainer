"""The fingerprint of what a piece was made from. If it has not changed, there is no need to make the piece again."""

import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).parent
WORDS = {
    "title",
    "subtitle",
    "composer",
    "collection",
    "about",
    "rights",
    "palette",
    "ambience",
    "kids",
    "level",
}


def meaning(name: str) -> str:
    """What the code of a module does, whatever its comments, its layout and the pieces it lists."""
    tree = ast.parse((HERE / name).read_text(encoding="utf-8"))
    tree.body = [
        x for x in tree.body if not (isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "LIST")
    ]
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (
            isinstance(body, list)
            and body
            and isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
        ):
            node.body = body[1:]
    return ast.dump(tree)


def fingerprint(
    fields: dict, modules: tuple[str, ...], sources: tuple[Path, ...] = (), kind: str = ""
) -> str:
    """`fields`: the piece. Its words and its colours are left out: they change nothing in the music."""
    music = repr(sorted((k, v) for k, v in fields.items() if k not in WORDS))
    texts = [p.read_text(encoding="utf-8") for p in sources]
    return hashlib.sha1("".join([music, *texts, *map(meaning, modules)]).encode()).hexdigest()[:11] + kind
