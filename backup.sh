#!/bin/bash
DATE=$(date +%Y-%m-%d_%H-%M-%S)
tar -czf ~/backups/site_backup_$DATE.tar.gz /var/www/html
echo "Backup successfully created: site_backup_$DATE.tar.gz"
