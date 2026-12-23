#!/usr/bin/env bash
set -euo pipefail

sudo dnf update -y
sudo dnf install -y nginx mariadb-server git
sudo systemctl enable --now nginx mariadb

echo "<h1>AWS Web App + MariaDB Ready</h1>" | sudo tee /usr/share/nginx/html/index.html
sudo nginx -t
sudo systemctl reload nginx

systemctl is-active nginx mariadb
curl -I http://localhost
