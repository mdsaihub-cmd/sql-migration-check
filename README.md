# SQL Migration Check

Check migration filenames before running them locally or in CI. The checker catches duplicate version prefixes, malformed filenames, and mixed prefix widths that can produce different orders when sorted as filenames or numbers.

## Run

Requires Python 3.9 or newer. The tool uses only the Python standard library.

```sh
python3 check_migrations.py supabase/migrations
```

Pass the directory that directly contains the migration files. Use filenames such as `0001_create_tables.sql` or `20260101090000_create_tables.sql`. Use a single prefix width per directory. Gaps in version numbers are allowed. The tool ignores subdirectories and reads filenames only.

Exit codes are `0` for a clean directory, `1` for validation errors or an empty migration directory, and `2` for invalid usage or an unreadable directory. Use the same command as a step in your existing CI workflow.

SQL syntax, database compatibility, and migration safety require separate checks against a disposable database.

## Tests

```sh
python3 -B -m unittest -v
```
