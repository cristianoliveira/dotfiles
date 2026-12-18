# nvim

Neovim configuration managed with [lazy.nvim](https://github.com/folke/lazy.nvim).

```
init.lua
  ├── lua/vim.lua          Core settings (tabs, search, undo, perf…)
  ├── lua/plugins.lua      Plugin definitions (lazy.nvim)
  └── lua/customization/
        ├── plugins/        Custom mini-plugins (grepapp, reminder, argpoon)
        ├── commands/       Custom commands (obsidian, git, visual-modes…)
        ├── autocmds.lua    Auto commands
        ├── functions/      Helpers (vimscript→lua, selection utils)
        ├── mappings/       Keymaps, one file per feature
        ├── settings/       Plugin-specific configs (lsp, treesitter, ale…)
        └── utils/          Shared utilities (aio, fn, runner, formatters)
```

## Plugins

| Category | Plugins |
|---|---|
| Git | vim-fugitive, vim-rhubarb, gitsigns.nvim |
| LSP & completion | nvim-lspconfig, mason.nvim, nvim-cmp, lazydev.nvim |
| Fuzzy finder | Telescope + FZF-native |
| AI | supermaven, dogmeat |
| Editing | vim-surround, vim-visual-multi, Comment.nvim, UltiSnips |
| Syntax | nvim-treesitter + textobjects |
| UI | solarized.nvim (dark neo), indent-blankline, vim-airline, which-key |
| Debug | nvim-dap (Go) |
| Search | csgithub.nvim, curl.nvim |
| Tooling | vim-sleuth, vim-projectionist |

## Key bindings

- **Leader:** `<Space>`
- `<leader>gp` / `<leader>gn` — Previous / next git hunk
- `<leader>ph` — Preview hunk
- `<leader>ghs` — Search on GitHub (by extension)
- `<leader>rhsf` — Search on GitHub (by filename)
- `<C-l>` — UltiSnips expand / jump forward
- `<C-Space>` — Select syntax node / expand to parent
- `<M-Space>` — Shrink syntax selection to child
- `<C-s>` (visual) — Expand to parent (replaces legacy scope selection)

Full keymaps in `lua/customization/mappings/`.

## Snippets

Custom UltiSnips snippets live in `mysnippets/`. Mostly geared toward note-taking and daily workflows.

## Settings

- **Indent:** 2 spaces (tabstop/shiftwidth/softtabstop)
- **Line numbers:** relative + absolute on current line
- **Color column:** 80
- **Mouse:** enabled
- **Perf:** `re=0`, `synmaxcol=512`, lazyredraw, no swap/backup files
- **Undo:** persistent (`undofile`), 1000 levels

## Requirements

- Neovim ≥ 0.12 (Tree-sitter and textobjects use their `main` branches)
- Git (for lazy.nvim bootstrap)
- Tree-sitter CLI ≥ 0.26.1, C compiler, curl, and tar (for parser installation)
- Node / Go runtimes for LSP servers (via mason)

Shared Nix packages provide the Tree-sitter CLI. Rebuild the system after updating
these packages. Check `tree-sitter --version` if an older CLI on your `PATH` takes
precedence over the system version.

Pulling the dotfiles does not update existing Lazy plugin checkouts. If Markdown
fails with a `conceal_line` traceback in `nvim-treesitter/query_predicates.lua`,
restore the locked Tree-sitter plugins before updating the parsers:

1. Run `:Lazy restore nvim-treesitter nvim-treesitter-textobjects` and wait for it to finish.
2. Restart Neovim, then run `:TSUpdate`.
3. Restart any other open Neovim sessions so they stop using the old plugin code.

Missing configured parsers install asynchronously. Reopen the buffer after
installation to enable highlighting.

## Tree-sitter regression check

After installing plugins and parsers, run from `nvim/`:

```sh
nvim --headless --noplugin -u NONE -l tests/treesitter_spec.lua
```

This checks Markdown injections, source edits, Lua indentation, function motions,
parameter edits, native node selection, and filetypes without parsers.
