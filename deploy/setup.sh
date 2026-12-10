#!/bin/sh
# Ejecutar en la VM (Ubuntu 24.04, Oracle Always Free) desde /opt/cunadeitor, con sudo.
set -e
apt-get update && apt-get install -y python3 caddy
timedatectl set-timezone Europe/Madrid
cat > /etc/caddy/Caddyfile <<'CADDY'
:80 {
	root * /opt/cunadeitor/site
	file_server browse
}
CADDY
systemctl reload caddy
# El sitio se publica a las 09:00 y algo más tarde; generamos a las 10:00.
echo '0 10 * * * root cd /opt/cunadeitor && python3 cunadeitor.py >> /var/log/cunadeitor.log 2>&1' > /etc/cron.d/cunadeitor
# Las imágenes de Oracle traen iptables cerrado salvo el 22.
iptables -I INPUT 6 -p tcp --dport 80 -j ACCEPT && netfilter-persistent save
python3 cunadeitor.py
