# my-obsidian-config

My [Obsidian](https://obsidian.md) setup: settings, plugins with their configuration, and the
[Catppuccin](https://github.com/catppuccin/obsidian) theme. One `make` installs it on a new computer.

![Obsidian with the Catppuccin theme, a task panel and a calendar](docs/screenshot.png)

*Screenshot taken in a demo vault. Panel layout is not part of the configuration.*

## Installation

### Requirements

- macOS or Linux
- `git`, `make` and `python3` (on macOS, run `xcode-select --install` to get all three)
- [Homebrew](https://brew.sh), only if you want `make` to install Obsidian for you on macOS

On Linux, install Obsidian yourself from [obsidian.md/download](https://obsidian.md/download).

### Steps

1. Clone the repository and run `make`:

   ```bash
   git clone https://github.com/aperezcastagnino/my-obsidian-config.git
   cd my-obsidian-config
   make
   ```

   This creates the vault in `~/Documents/my-vault`. That name is only a placeholder, so pick your own:

   ```bash
   make VAULT="$HOME/Documents/<your-vault-name>"
   ```

   The folder can be new or an existing vault. To avoid typing the path every time, save it in a `local.mk` file,
   which git ignores:

   ```bash
   echo 'VAULT := $(HOME)/Documents/<your-vault-name>' > local.mk
   ```

2. In Obsidian, choose **Open folder as vault** and select that folder.
3. Click **Trust author and enable plugins**.
4. Optional: add your API key in **Settings > Granola Sync**, or disable that plugin if you don't use Granola.

If the vault already has a configuration, quit Obsidian first. The previous configuration is saved in
`.obsidian.backup-<date>` inside the vault. Your notes are not modified.

## Plugins

| Plugin | What it is for |
|---|---|
| **Notes and tasks** | |
| Calendar | Monthly calendar in the sidebar that opens the daily note for each day |
| Checklist | Sidebar panel that collects the tasks tagged `#todo` from all notes |
| Kanban | Boards with columns and cards, saved as Markdown |
| Excalidraw | Drawings and diagrams |
| Granola Sync | Imports meeting notes from [Granola](https://www.granola.ai) (needs an API key) |
| **Search and navigation** | |
| Omnisearch | Searches all notes, sorted by relevance |
| Homepage | Opens a chosen note or view as the home page |
| Mononote | Keeps each note in a single tab |
| Remember Cursor Position | Reopens each note where you left off |
| Settings Search | Searches the settings (archived, does not load in Obsidian 1.16.2) |
| **Writing** | |
| Outliner | Moves and folds list items together with their sub-items |
| Highlightr | Highlights text in several colors |
| cMenu | Floating toolbar with formatting buttons |
| Paste URL into Selection | Turns selected text into a link when you paste a URL |
| Dictionary | Definitions and synonyms, from online services |
| **Appearance** | |
| Banners | Header images for notes |
| Image Toolkit | Zooms and rotates images when you click them |
| Style Settings | Adjusts the options that a theme offers |
| Theme Picker | Previews and switches installed themes |
| Last Modified Timestamp | Shows creation and modification dates in the status bar |
| **Export** | |
| Better Export PDF | PDF export with preview, bookmarks, header and footer |

## Commands

| Command | What it does |
|---|---|
| `make` | Installs Obsidian if it is missing (macOS), then the configuration |
| `make install` | Installs only the configuration |
| `make export` | Updates this repository from your vault |
| `make check` | Checks that no plugin or theme files are missing and that there are no secrets |
| `make help` | Lists the commands |

All of them accept `VAULT=<path>` where it applies.

## Saving configuration changes

```bash
make export
git add -A
git commit -m "Update config"
git push
```

`make export` includes every installed plugin and the active theme.

## What is not included

- Notes
- API keys and tokens: `make export` removes them, and `make check` fails if it finds one
- Open tabs, panel layout, recent files and cursor positions
- Installed themes that are not active

## Third-party software

The plugins in `config/plugins` and the theme in `config/themes` belong to their authors and keep their own
licenses (MIT, MPL-2.0, GPL-3.0 or AGPL-3.0). Each plugin's `manifest.json` names its author, and the source code is
linked from the [Obsidian plugin directory](https://obsidian.md/plugins).
