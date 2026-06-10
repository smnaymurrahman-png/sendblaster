# SendBlaster — Deployment (DigitalOcean + Docker + Caddy)

Target: the server brain runs 24/7 at **https://app.nebs-it.com**.
Stack: MySQL + Laravel (PHP-FPM) + Caddy (automatic HTTPS), all via Docker.

---

## What Nabil does (accounts + DNS)

### 1. Create the server (droplet)
1. Sign up / log in at **digitalocean.com**.
2. **Create → Droplets**.
3. Choose **Ubuntu 24.04 LTS**.
4. Plan: **Basic → Regular → $6/mo** (1 GB) is fine to start.
5. Region: pick the closest (e.g. Singapore/Bangalore for Bangladesh).
6. Authentication: **SSH key** (preferred) or a strong password.
7. Hostname: `sendblaster`. Click **Create Droplet**.
8. Copy the droplet's **public IP address** (e.g. `159.xx.xx.xx`).

### 2. Point the domain
In wherever **nebs-it.com** DNS is managed, add an **A record**:
- **Host/Name:** `app`
- **Value/Points to:** the droplet IP
- **TTL:** default

Result: `app.nebs-it.com → droplet IP`. (DNS can take a few minutes to hours.)

Then tell me the **droplet IP** + give me SSH access (or run the commands below
yourself). I'll handle the rest.

---

## What I do on the server (deploy)

```bash
# 1. Install Docker
curl -fsSL https://get.docker.com | sh

# 2. Get the code
git clone <repo-url> sendblaster && cd sendblaster
#   (or copy the project folder up to the server)

# 3. Configuration
cp .env.deploy.example .env
cp server/.env.production.example server/.env
#   set a strong DB_PASSWORD (the SAME value in BOTH .env files)
#   set APP_DOMAIN=app.nebs-it.com in both

# 4. Build + start (Caddy auto-fetches the HTTPS certificate)
docker compose up -d --build

# 5. App key + first admin account
docker compose exec app php artisan key:generate --force
docker compose exec app php artisan tinker --execute="\
  \App\Models\User::create([
    'name'=>'SM Naymur Rahman Nabil',
    'email'=>'naymurrahman056@gmail.com',
    'role'=>'admin',
    'password'=>'<A_STRONG_PASSWORD>'
  ]);"
```

Migrations run automatically on first boot (see `server/docker/entrypoint.sh`).

### Verify
- Open **https://app.nebs-it.com/login** → the admin login page over HTTPS.
- The desktop app's `SERVER_URL` is switched to `https://app.nebs-it.com`
  before we build the installers (Phase 7, Stage E).

---

## Daily backups (Stage D)
A cron job dumps the database nightly and keeps the last 7 days:
```bash
0 2 * * *  docker compose exec -T db mysqldump -uroot -p"$DB_PASSWORD" sendblaster \
           | gzip > /root/backups/sendblaster-$(date +\%F).sql.gz
```
Plus a tested restore before launch.

## Update later
```bash
cd sendblaster && git pull && docker compose up -d --build
```
