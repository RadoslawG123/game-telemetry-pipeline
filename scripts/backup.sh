#!/usr/bin/env bash
# Backup of the telemetry database, run on the server every night by cron (D40).
# Saves one compressed file per run on a separate disk and deletes old files.
#
# Run by hand:  bash scripts/backup.sh
# Restore:      see README.md

# Stop at the first error, also when a variable is not set.
set -euo pipefail
# New files are readable only by their owner: they contain the players' data (D5).
umask 077

BACKUP_DIR=/mnt/telemetry-backup
KEEP_DAYS=7

# Go to the repository folder, where docker compose finds its files and .env.
# Cron starts scripts in the home folder.
cd "$(dirname "$0")/.."

# If the disk is not attached, the folder still exists, but on the system disk.
# Then fail instead of saving the backup next to the database.
if ! mountpoint -q "$BACKUP_DIR"; then
	echo "$(date -u '+%F %T') ERROR: $BACKUP_DIR is not mounted, no backup made" >&2
	exit 1
fi

file="$BACKUP_DIR/telemetry_$(date -u '+%Y-%m-%d_%H%M%S').dump"

# pg_dump runs inside the database container, so it has the same version as the
# server and needs no password. Until it is checked, the file is called *.partial.
docker compose exec -T db \
	sh -c 'pg_dump --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --format=custom' \
	> "$file.partial"

# Read the whole file back (without restoring it anywhere) to catch a damaged copy.
docker compose exec -T db pg_restore --file=/dev/null < "$file.partial"
mv "$file.partial" "$file"

# Reached only after a successful backup, so when backups start to fail,
# the last good files are kept.
find "$BACKUP_DIR" -maxdepth 1 -name 'telemetry_*.dump*' -mtime "+$((KEEP_DAYS - 1))" -delete

echo "$(date -u '+%F %T') OK: $file ($(du -h "$file" | cut -f1))"
