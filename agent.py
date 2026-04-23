import json
from pathlib import Path
from anthropic import Anthropic

client = Anthropic()
MODEL = "claude-opus-4-7"


# ---------- Tool implementations ----------

def read_file(path: str) -> str:
    return Path(path).read_text()


def list_files(path: str = ".") -> str:
    entries = []
    for item in sorted(Path(path).iterdir()):
        entries.append(item.name + "/" if item.is_dir() else item.name)
    return json.dumps(entries)


def edit_file(path: str, old_str: str, new_str: str) -> str:
    if old_str == new_str:
        raise ValueError("old_str and new_str must differ")

    p = Path(path)

    # Create a new file when old_str is empty and path doesn't exist.
    if not p.exists():
        if old_str == "":
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(new_str)
            return f"Created {path}"
        raise FileNotFoundError(path)

    content = p.read_text()
    count = content.count(old_str)
    if count == 0:
        raise ValueError("old_str not found in file")
    if count > 1:
        raise ValueError(f"old_str matches {count} locations; make it unique")

    p.write_text(content.replace(old_str, new_str, 1))
    return "OK"


# ---------- Tool schemas (what Claude sees) ----------

TOOLS = [
    {
        "name": "read_file",
        "description": "Read the contents of a file at a given relative path. Use this when you want to see what's inside a file. Do not use this on directories.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path to the file."}
            },
            "required": ["path"],
        },
    },
    {
        "name": "list_files",
        "description": "List files and directories at the given path (non-recursive). Defaults to the current directory. Directories end with a '/'.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Optional relative path. Defaults to current directory."}
            },
        },
    },
    {
        "name": "edit_file",
        "description": (
            "Edit a text file by replacing old_str with new_str. "
            "old_str must match exactly once in the file. "
            "If the file doesn't exist and old_str is empty, the file will be created with new_str as its content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file."},
                "old_str": {"type": "string", "description": "Text to find (must match exactly once). Empty string to create a new file."},
                "new_str": {"type": "string", "description": "Text to replace it with."},
            },
            "required": ["path", "old_str", "new_str"],
        },
    },
]

TOOL_FUNCS = {
    "read_file": read_file,
    "list_files": list_files,
    "edit_file": edit_file,
}


def execute_tool(name: str, tool_input: dict) -> tuple[str, bool]:
    """Run a tool. Returns (result_str, is_error)."""
    if name not in TOOL_FUNCS:
        return f"Unknown tool: {name}", True
    try:
        result = TOOL_FUNCS[name](**tool_input)
        return str(result), False
    except Exception as e:
        return f"{type(e).__name__}: {e}", True


# ---------- The agent loop ----------

def run():
    conversation = []
    print("Chat with Claude (Ctrl-C to quit)")
    read_user_input = True

    while True:
        if read_user_input:
            try:
                user_input = input("\033[94mYou\033[0m: ")
            except (EOFError, KeyboardInterrupt):
                break
            conversation.append({"role": "user", "content": user_input})

        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            tools=TOOLS,
            messages=conversation,
        )
        conversation.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "text":
                print(f"\033[93mClaude\033[0m: {block.text}")
            elif block.type == "tool_use":
                print(f"\033[92mtool\033[0m: {block.name}({json.dumps(block.input)})")
                result, is_error = execute_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                    "is_error": is_error,
                })

        if tool_results:
            # Send the tool results back as a "user" turn; don't prompt the human.
            conversation.append({"role": "user", "content": tool_results})
            read_user_input = False
        else:
            # Claude only sent text; wait for the human again.
            read_user_input = True


if __name__ == "__main__":
    run()