"""Labels to stick on the tools."""

WIDTH = 30


def make_label(tool, config):
    lines = [
        config["library"]["name"],
        tool["name"],
        tool["id"],
    ]
    border = "+" + "-" * (WIDTH + 2) + "+"
    body = [f"| {line[:WIDTH].ljust(WIDTH)} |" for line in lines]
    return "\n".join([border, *body, border])
