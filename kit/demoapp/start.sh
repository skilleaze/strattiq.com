#!/bin/bash
# Starts the local WhatsEaze demo app used for filming (fake data only, nothing connects to WhatsApp).
# Needs: the private repo skilleaze/whatseaze-dashboard cloned at $DASH (npm ci done), Postgres 16, Chrome.
set -e
K=$(cd "$(dirname "$0")" && pwd); DASH=${DASH:-/home/claude/whatseaze-dashboard}; W=/tmp/wzdemo
mkdir -p $W && chown postgres $W
if [ ! -d $W/d ]; then su postgres -c "/usr/lib/postgresql/16/bin/initdb -D $W/d -A trust >/dev/null"; fi
su postgres -c "/usr/lib/postgresql/16/bin/pg_ctl -D $W/d -o '-p 5499 -k $W' -l $W/log start" >/dev/null 2>&1 || true; sleep 2
psql -h $W -p 5499 -U postgres -q -c "drop database if exists wzdemo" -c "create database wzdemo"
export DATABASE_URL="postgres://postgres@localhost:5499/wzdemo?host=$W" JWT_SECRET="local-demo-only-$(head -c 24 /dev/urandom | base64 | tr -dc a-zA-Z0-9)-film"
export OPENWA_URL=http://127.0.0.1:5701 OPENWA_API_KEY=mock PORT=5800 NODE_ENV=development HOUSEKEEPING_DELAY_MS=99999999 DEMO_BUSINESS_IDS=d0000000-0000-4000-8000-000000000001 DASH
python3 -c "import base64,io;import qrcode" 2>/dev/null || pip install -q qrcode pillow --break-system-packages
python3 -c "
import qrcode,base64,io
im=qrcode.make('https://whatseaze.com/demo-not-a-real-link', box_size=8, border=2); b=io.BytesIO(); im.save(b,'PNG')
open('/tmp/qr.txt','w').write('data:image/png;base64,'+base64.b64encode(b.getvalue()).decode())"
pkill -f "node .*mockwa.js" || true; pkill -f "node server.js" || true
(node $K/mockwa.js > $W/mockwa.log 2>&1 &)
cd $DASH && (node server.js > $W/app.log 2>&1 &); sleep 10   # first start creates the schema
pkill -f "node server.js"; sleep 1
psql -h $W -p 5499 -U postgres -d wzdemo -q -f $K/seed.sql
psql -h $W -p 5499 -U postgres -d wzdemo -q -c "update wz.users set password_hash='local-demo-no-login'; update wz.leads set stage_at = now() - (now() - stage_at) where true"
# The seed is a snapshot taken 2026-12-23: move every timestamp forward so the demo data always looks recent (analytics "7 days" etc.)
psql -h $W -p 5499 -U postgres -d wzdemo -q -At -c "select format('update wz.%I set %I = %I + (now() - timestamptz ''2026-12-23 17:00+04'') where %I is not null;', table_name, column_name, column_name, column_name) from information_schema.columns where table_schema='wz' and data_type like 'timestamp%'" | psql -h $W -p 5499 -U postgres -d wzdemo -q >/dev/null
(node server.js > $W/app.log 2>&1 &); sleep 8
for u in owner:a0000000-0000-4000-8000-000000000001 fresh:a0000000-0000-4000-8000-000000000009; do
  node -e "console.log(require('$DASH/node_modules/jsonwebtoken').sign({sub:'${u#*:}'},process.env.JWT_SECRET,{expiresIn:'2d'}))" > $W/tok-${u%%:*}.txt; done
cat > $K/users.json <<J
{"owner": {"token_file": "$W/tok-owner.txt", "biz": "d0000000-0000-4000-8000-000000000001"},
 "fresh": {"token_file": "$W/tok-fresh.txt", "biz": "d0000000-0000-4000-8000-000000000002",
           "reset": "psql -h $W -p 5499 -U postgres -d wzdemo -q -c \\"delete from wz.wa_sessions where business_id='d0000000-0000-4000-8000-000000000002'\\"; curl -s -X POST localhost:5701/mock/reset >/dev/null"}}
J
curl -s -o /dev/null -w "demo app %{http_code}\n" http://localhost:5800/app
