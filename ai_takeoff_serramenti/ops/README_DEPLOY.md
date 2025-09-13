# Deploy produzione (Docker + systemd)

## Prerequisiti
- Ubuntu 22.04+ (consigliato)
- Docker e Docker Compose installati
- Utente con permessi `sudo`

## Passi

1) Copia progetto sul server (o usa Git)
```bash
scp -r ai_takeoff_serramenti/ user@server:/srv/ai_takeoff_serramenti
```

2) Esegui deploy di test (primo run interattivo)
```bash
cd /srv/ai_takeoff_serramenti/ops
bash deploy.sh
# La UI sarà su http://SERVER_IP:8501
```

3) Installa servizio systemd
```bash
sudo cp /srv/ai_takeoff_serramenti/ops/takeoff-ui.service /etc/systemd/system/takeoff-ui.service
sudo systemctl daemon-reload
sudo systemctl enable --now takeoff-ui
sudo systemctl status takeoff-ui
```

4) Aggiornamenti in futuro
```bash
cd /srv/ai_takeoff_serramenti
git pull            # se usi Git
sudo systemctl restart takeoff-ui
```

## Note
- La variabile `UI_LINK_BASE` deve essere impostata **anche in n8n** (Settings → Variables) con lo stesso URL (es. `http://SERVER_IP:8501`).
- La rete Docker `takeoff_net` viene creata automaticamente al primo deploy: utile se vuoi collegare altri container (es. un worker).
- I file della UI sono montati in bind `-v /srv/ai_takeoff_serramenti:/app`, così puoi modificare gli script senza rebuild (tranne dipendenze). Per aggiornare dipendenze, il servizio fa **build** prima di avviare.

## Sicurezza
- Esporre la porta 8501 dietro un reverse proxy (es. nginx) con HTTPS.
- Limitare l’accesso all’IP dell’ufficio o con autenticazione del proxy.
