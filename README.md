# Kali File Manager (KFM)

Security-first, Python-based CLI file manager tuned for Kali/Linux workflows. Includes safe defaults, undoable operations with bounded backups, forensic viewers, and security tooling (hashing + multi-pass shred).

## Key Features
- File/dir ops with confirmations: create, copy, move, rename, delete, recursive delete
- Safety rails: validators, size-capped undo stack, optional confirmations
- Security: `shred` (multi-pass secure delete), MD5/SHA256 hashing, permissions/ownership views
- Forensics: text pager, hex viewer, rich metadata, disk usage, duplicate finder
- Convenience: bookmarks, history, show hidden toggle, compression (zip/unzip), settings manager

## Install & Run
```bash
pip install -r requirements.txt
python main.py
```
- Python 3.8+ recommended. Works best on Linux (ownership/permissions details rely on POSIX APIs).
- First launch creates `data/` for bookmarks and history.

## Command Cheatsheet
| Action | Command | Notes |
| --- | --- | --- |
| Change dir | `cd <path>`, `cd ..`, `cd -` | toggle hidden: `ls -a` |
| Make | `touch <name>`, `mkdir <name>` | name validation included |
| Copy/Move | `cp <src> <dest>`, `mv <src> <dest>` | dirs supported |
| Rename | `rename <old> <new>` | prevents conflicts |
| Delete | `rm <file>`, `rmdir <dir>` | asks to confirm (configurable) |
| Undo | `undo` | reverts recent create/rename/move/copy/delete when backup available |
| Secure delete | `shred <file>` | multi-pass overwrite, must type `DELETE` |
| Inspect | `view <file>`, `hex <file>`, `meta <file>`, `perm <file>`, `owner <file>` | paging with `q` |
| Hashes | `hash <file>` | MD5 and SHA256 |
| Search | `find <pattern>` (cwd), `search <pattern>` (recursive) | limited to first 50 recursive results |
| Compression | `zip <folder>`, `unzip <archive.zip>` | shows progress |
| Bookmarks | `bookmarks`, `bookmarks add <name>`, `bookmarks goto <name>` | stored in `data/bookmarks.json` |
| Settings | `settings`, `settings set <key> <val>` | see defaults in `src/config/settings.py` |
| Info | `info`, `disk`, `duplicates` | system and storage helpers |

## Safety & Undo
- Undo keeps the last 20 actions and skips backups over 50MB (reported to the user).
- Secure delete is irreversible; confirmations are required. Use in a safe directory when testing.

## Testing
```bash
python test.py                  # quick integration
python comprehensive_test.py    # broader coverage
python final_interactive_test.py # guided, sandboxed walkthrough
```
Tests operate in temp directories and do not touch real data.

## Project Layout
```
main.py                 # Entry point
src/                    # Core, operations, features, utils, config
data/                   # Runtime state (bookmarks/history)
test.py, comprehensive_test.py, final_interactive_test.py
test_area/              # Sample files for manual play
```

## Notes
- Some permission/ownership displays require POSIX; on Windows those fields may be limited.
- Keep `confirm_deletions` enabled unless you are in a disposable workspace.
