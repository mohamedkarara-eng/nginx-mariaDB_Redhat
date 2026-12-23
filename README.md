# AWS Web App Server + MariaDB

Deployment setup on an AWS EC2 Linux instance running **Nginx** and **MariaDB**.

## Architecture & Security
- **HTTP (Port 80):** Open in Security Group for Nginx web traffic.
- **SSH (Port 22):** Restricted access for administration.
- **MariaDB (Port 3306):** Kept internal (`localhost` only); not exposed publicly.

## Verification
- Browser check: `http://<PUBLIC_IP>` displays `AWS Web App + MariaDB Ready`.
- Service check: `systemctl is-active nginx mariadb`
- Database check: `sudo mariadb -e "SHOW DATABASES LIKE 'app_db';"`
