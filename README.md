# MDP parser and simulator

The Python dependencies are declared in `pyproject.toml` and pinned in `uv.lock`.
The Nix development shell provides Python 3.14, uv, Graphviz's `dot`, the ANTLR
generator, Tk for graphical windows, and native runtime libraries for Python wheels.

## Start developing on NixOS

From the project directory:

```bash
nix develop
uv sync --locked
uv run python mdp.py ex.mdp
```

The simulator opens a Matplotlib window and prompts for actions in the terminal.
Use `uv run python ...` to run other Python commands with the project environment;
manual venv activation is unnecessary. Enter the development shell before running
commands so native libraries and `dot` are available.

If the flake files are new and untracked in a Git checkout, stage `flake.nix` and
`flake.lock` first, or use `nix develop path:.` until they are tracked.

For automatic environment loading with direnv, run `direnv allow` once. The
included `.envrc` loads the flake; run `uv sync --locked` after cloning or pulling
changes to the Python dependencies.

## Zed

Launch Zed from the development shell:

```bash
zeditor .
```

Open a Python file and select `.venv/bin/python` using `toolchain: select` in the
command palette. Open a new integrated terminal after changing environments.
Use `task: spawn` to choose **Run MDP simulator** or **Sync Python dependencies**.
Other distributions may name the editor command `zed`.

## Manage dependencies

Add Python packages with `uv add PACKAGE` from the development shell, and commit
both `pyproject.toml` and `uv.lock`. Add native tools and libraries in `flake.nix`.
Commit `flake.lock` as well. Keep `.venv/` and `.direnv/` out of version control.

To regenerate the lexer, parser, and listener from `gram.g4`:

```bash
antlr4 -Dlanguage=Python3 gram.g4
```

Keep the ANTLR generator and `antlr4-python3-runtime` versions aligned. The Python
runtime is pinned to 4.13.2 to match the currently checked-in generated files.

## Teammates without Nix

Install uv, a supported Python version (3.12 through 3.14), and the native Graphviz
application using your platform's package manager. Python also needs Tk support
for Matplotlib's interactive windows. Then run:

```bash
uv sync --locked
uv run python mdp.py ex.mdp
```

The Python lockfile is shared across platforms; non-Nix users supply the native
tools themselves. Code diagnostics in the generated ANTLR files and the existing
type annotations are separate from dependency installation.
