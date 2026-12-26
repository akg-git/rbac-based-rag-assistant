# DocuFi Deployment Strategy (OCI)

## 1. Architecture and endpoints

- **Host:** Oracle Cloud Infrastructure VM, Oracle Linux 9.8 (`opc`), x86_64.
- **Repository:** `/home/opc/DocuFi`; Python 3.12 virtual environment: `/home/opc/DocuFi/venv`.
- **Public app:** **https://ashishku.ddns.net/** (hostname managed at https://my.noip.com/;).
- **Routing:** 
        Nginx (`80/443`) → Streamlit (`127.0.0.1:8501`) at `/`; 
        FastAPI (`127.0.0.1:8000`) at `/api/`
        Nginx strips `/api/` before forwarding. 
        Both app ports remain private.
- **Services:** All services enabled under systemd
        `docufi.service` (`app.main:app`, one Uvicorn worker),
        `docufi-streamlit.service`, 
        `nginx`
- **Frontend setting:** 
        `/home/opc/DocuFi/.streamlit/secrets.toml` contains `BACKEND_URL = "https://ashishku.ddns.net/api"`. (Keep secrets/configuration out of Git.)
- **Data:** 
        `static/data/chroma_db/`, 
        `static/data/structured_queries.duckdb`, 
        `static/uploads/`.

## 2. Deployment process and key commands

1. **OCI networking:** 
        Allow inbound TCP - `22` (SSH), `80` (HTTP), `443` (HTTPS) in OCI security list and firewalld; 
        Do not expose `8000` or `8501`. 
        Connect via `ssh -i <key-file> opc@<public-ip>`.
2. **Application:** 
        Clone into `/home/opc/DocuFi`; 
        Use the existing Python 3.12 venv, install application dependencies, and configure production `.env` with restricted permissions. 
        Preserve lazy embedding initialization. 
        Run FastAPI as `docufi.service` with one worker on `127.0.0.1:8000`.
3. **Nginx:** 
        Reverse proxy from `/` to `http://127.0.0.1:8501` with WebSocket `Upgrade`/`Connection` headers. 
        Proxy `/api/` to `http://127.0.0.1:8000/`. 
        Existing file: `/etc/nginx/default.d/docufi.conf`; 
        Parent server/TLS config: `/etc/nginx/nginx.conf`. 
        Block public `/docs`, `/redoc`, `/openapi.json`.
4. **Domain:** 
        Set No-IP `ashishku.ddns.net` A record to the OCI public IP; 
        Verify DNS and `http://ashishku.ddns.net/` before certificate issuance.
5. **HTTPS:** 
        Install Certbot from Oracle EPEL and issue certificate for the hostname (commands below). 
        Enable renewal timer and test dry run; redirect HTTP to HTTPS.
6. **Streamlit:** 
        Run `app/DocuFi-Frontend/landing_page.py` via `docufi-streamlit.service` as `opc`, 
        Working directory `/home/opc/DocuFi`, bound to `127.0.0.1:8501`. 
        Set `BACKEND_URL` above. 
        Configure `Restart=on-failure` and enable the service.

### Certificate installation and verification (OCI SSH)

```bash
sudo dnf install -y oracle-epel-release-el9
sudo dnf --enablerepo=ol9_developer_EPEL install -y certbot python3-certbot-nginx
certbot --version
sudo nginx -t
sudo certbot --nginx -d ashishku.ddns.net
sudo certbot certificates
sudo certbot renew --dry-run
systemctl list-timers --all | grep -i certbot
curl -I https://ashishku.ddns.net/
curl -I http://ashishku.ddns.net/
```

**Certificate details (recorded at issuance):**

| Field | Value |
|---|---|
| Certificate name / domain | `ashishku.ddns.net` |
| Serial number | `6bc8811d1d45673dcd7d33c80023b2ab135` |
| Key type | ECDSA |
| Expiry | `2027-03-22 13:53:18+00:00` (89 days valid when recorded) |
| Certificate | `/etc/letsencrypt/live/ashishku.ddns.net/fullchain.pem` |
| Private key | `/etc/letsencrypt/live/ashishku.ddns.net/privkey.pem` (path only; never share contents) |

## 3. Challenges and mitigations

| Challenge | Mitigation |
|---|---|
| ChromaDB required SQLite ≥ 3.35; OS SQLite was 3.34.1 | Installed `pysqlite3-binary==0.5.4.post2` and used the working startup import workaround. |
| systemd `203/EXEC` for venv Python and Streamlit launcher under SELinux | Applied persistent `bin_t` file contexts using `semanage fcontext` and `restorecon`; *SELinux remains enforcing*. |
| Nginx `502` when proxying to FastAPI | Enabled `sudo setsebool -P httpd_can_network_connect on`. |


## 4. Regular Release Update Process

Run in OCI SSH terminal as user `opc`.
```bash
# 1. Navigate to the repository
cd /home/opc/DocuFi
# 2. Check local changes
# Ensures no unexpected changes could conflict with the update. Do not discard production data.
git status --short

# 3. Fetch and Review the latest code
git fetch origin main

git diff --stat HEAD..origin/main
git diff --name-status HEAD..origin/main

# 4. Apply the update
git pull --ff-only origin main

# This updates the existing repository without creating a merge commit.
# Never use git reset --hard or git clean -fd to resolve production conflicts.

# 5. Restart FastAPI
sudo systemctl restart docufi

# 6. Restart Streamlit (if UI changes)
sudo systemctl restart docufi-streamlit

# 7. Verify

# Verify Application Status
sudo systemctl status docufi docufi-streamlit nginx
curl -I https://ashishku.ddns.net/ (or)
curl -i https://ashishku.ddns.net/api/health

# Verify the deployed Git commit
# The commit should match the latest intended main commit.
git log -1 --oneline
git status --short

```


## 5. Operations and backups

```bash
systemctl is-enabled docufi docufi-streamlit nginx
systemctl is-active docufi docufi-streamlit nginx
sudo ss -lntp | grep -E ':8000|:8501|:80|:443'
getenforce
free -h
df -h /
curl -i https://ashishku.ddns.net/api/health
sudo nginx -t
```

- Backup script: `/home/opc/backup_docufi.sh`; destination: `/home/opc/backups/docufi/` (restricted permissions).
- Backs up full ChromaDB directory, DuckDB file, and uploads; stops FastAPI briefly to avoid active writes, then restarts it; retains latest 7 archives.
- Weekly systemd timer: `docufi-backup.timer` (Monday 02:00 in VM timezone), triggering `docufi-backup.service`.
- Check schedule: `systemctl list-timers --all | grep docufi-backup`.
- Validate backup archives and service recovery after runs. `Off-VM backup copy and restore test remain recommended.`
- Code updates: merge to `main` first; on OCI inspect `git status --short`, then fetch/review/pull deliberately. Do not reclone, overwrite production secrets/data, or restart services unnecessarily.

## 6. Deployment checklist

- [x] OCI network/firewall: SSH, HTTP, HTTPS only; backend/frontend ports private
- [x] FastAPI, Streamlit and Nginx deployed under enabled systemd services
- [x] No-IP hostname and HTTPS certificate configured
- [x] HTTP → HTTPS redirect and Certbot renewal dry-run verified
- [x] `/api/` routes to FastAPI; `/` routes to Streamlit
- [x] Public API documentation blocked
- [x] Login, RAG answer, logout verified end-to-end
- [x] ChromaDB ingestion/retrieval verified
- [x] Weekly backup timer configured
- [ ] Confirm next backup succeeds and archive is restorable
- [ ] Copy backups off VM and periodically test restore
- [ ] Apply merged code updates through reviewed Git pull and targeted service restarts