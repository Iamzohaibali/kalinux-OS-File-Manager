# KFM Command Quick Reference

Use this spelling-safe cheatsheet for Kali File Manager. Commands are case-insensitive; arguments are shown in angle brackets.

## Navigation
- `cd <path>` — change directory; `cd ..` parent; `cd -` previous
- `ls -a` — toggle hidden files display
- `history` — show visited paths
- `bookmarks`, `bookmarks add <name>`, `bookmarks goto <name>`, `bookmarks remove <name>`

## Files and Directories
- `touch <name>` — create file
- `mkdir <name>` — create directory
- `rm <file>` — delete file (asks to confirm by default)
- `rmdir <dir>` — delete directory recursively (asks to confirm)
- `rename <old> <new>` — rename file or directory
- `cp <src> <dest>` — copy file or directory
- `mv <src> <dest>` — move file or directory
- `undo` — revert last supported action (create/rename/move/copy/delete) when backup is available

## Viewing and Info
- `view <file>` — text pager (`q` quits)
- `hex <file>` — hex dump view
- `meta <file>` — metadata (size, times, inode, ownership)
- `perm <file>` — permissions detail
- `owner <file>` — owner/group info
- `info` — system snapshot
- `disk` or `du` — disk usage of current directory
- `duplicates` — find duplicate files in current directory tree

## Security
- `hash <file>` — MD5 and SHA256
- `shred <file>` — secure delete (type `DELETE` to confirm)
- `chmod <file> <mode>` — change permissions (e.g., 644 or +x)

## Search
- `find <pattern>` — search names in current directory
- `search <pattern>` — recursive search (shows first 50 matches)

## Compression
- `zip <folder>` — create zip archive
- `unzip <archive.zip>` — extract archive

## Settings
- `settings` — list settings
- `settings set <key> <value>` — update (examples: `confirm_deletions true`, `secure_delete_passes 3`, `lines_per_page 20`)
- `settings get <key>` — read setting
- `settings reset` — restore defaults (asks to confirm)

## Quick Examples
- Create a workspace and script:
  - `mkdir projects`; `cd projects`; `touch script.py`; `edit script.py` (type contents, end with `END`)
- Copy then rename safely:
  - `cp script.py script_backup.py`; `rename script_backup.py script_copy.py`
- Securely delete a secret file:
  - `shred secret.txt` → type `DELETE`
- Zip a directory and extract it:
  - `zip reports`; `unzip reports.zip`
- Adjust viewer paging to 30 lines:
  - `settings set lines_per_page 30`
- Turn off confirmations temporarily (use with care):
  - `settings set confirm_deletions false`
