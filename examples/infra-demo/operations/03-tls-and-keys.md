# 05.3 TLS and keys

Top of this document: [05-OPERATIONS](README.md) · Previous: [02-drain-and-accounts.md](02-drain-and-accounts.md) · Next: [04-monitoring.md](04-monitoring.md)

## TLS between client and backend

The backend's fRPC does not encrypt by itself, and the login password travels over it. In production, put the backend behind a TLS proxy (`tls-proxy`, nginx, port 9643). The UDP game traffic is already encrypted by Fomoxa's ticket mechanism and needs nothing more.

For the full path and the nginx configuration, see [Traffic path and where TLS is configured](../deploy/traffic-and-tls.md).

### 8.1 See which certificate the proxy presents

```bash
# The fingerprint of the certificate the server PRESENTS (compare with the client's pin)
openssl s_client -connect 127.0.0.1:9643 -servername fomoxa.local </dev/null 2>/dev/null \
    | openssl x509 -noout -fingerprint -sha256 -subject
```

Expected output (against the mock cluster's TLS endpoint):

```
sha256 Fingerprint=C5:B5:02:A6:03:68:15:A3:9E:6E:60:AC:21:39:86:51:BF:FB:9A:D4:FF:19:BD:D5:C6:39:7D:9F:F7:4C:51:67
subject=CN = fomoxa-mock
```

Remove the colons and you have the exact string for the client's `-tlspin:` (`C5B502A6...5167`).

### 8.2 Replace the certificate

```bash
./scripts/gen-tls-cert.sh -f                     # recreate tls.crt and tls.key, print the NEW pin
kubectl create secret tls fomoxa-tls -n fomoxa \
    --cert=deploy/secrets/tls/tls.crt --key=deploy/secrets/tls/tls.key \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/tls-proxy -n fomoxa
```

Then update the pin in every client (`-tlspin:` or the Tls Pin Sha256 field of `RoomJoiner`). Otherwise clients refuse the connection with a fingerprint mismatch.

### 8.3 Allow only the encrypted path

```bash
kubectl patch svc backend -n fomoxa -p '{"spec":{"type":"ClusterIP"}}'     # close 9600 to the outside
# (or on first run: TLS_ONLY=1 ./scripts/k8s-up.sh)
```

After that, clients must use `-backend:127.0.0.1:9643 -tlspin:...`. A k3d cluster still maps port 9600 to your machine, but with the service no longer a `LoadBalancer` nothing answers behind it. To undo it, run `kubectl apply -f deploy/k8s/backend.yaml`.

### 8.4 Production with a domain name

Use a certificate from a public CA (for example cert-manager with Let's Encrypt) for the `fomoxa-tls` secret. Then no pin is needed: the client checks against the Mozilla root store built into the library, and you pass only `-tls`. Point the domain at the `tls-proxy` service's IP. The certificate must list that domain in its SAN.

## The ticket key

The backend signs the [login tickets](../architecture/backend.md#login-tickets) of the players with `deploy/secrets/ticket`. Every backend needs the same key. Anyone who has it can log in as any player, so replace it when it may have leaked.

The quick way logs everyone out: write a new `deploy/secrets/ticket`, run `./scripts/gen-k8s-secrets.sh` and restart the backend.

To keep the players logged in, restart the backend three times:

```bash
# 1) accept the new key, but keep signing with the old one
openssl rand -hex 32 | tr -d '\n' > deploy/secrets/ticket.next
kubectl create secret generic fomoxa-backend-keys -n fomoxa \
    --from-file=backend=deploy/secrets/directory/backend \
    --from-file=backend-pod=deploy/secrets/backend-pod \
    --from-file=ticket=deploy/secrets/ticket \
    --from-file=ticket-accepted=deploy/secrets/ticket.next \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl set env deployment/backend -n fomoxa Fomoxa__Tickets__AcceptedKey__File=/secrets/backend/ticket-accepted
kubectl rollout restart deployment/backend -n fomoxa
```

2. Swap the two files, so that the new key signs and the old one is still accepted. Create the secret again and restart.
3. After 12 hours, the life of a ticket, remove the second key: run `./scripts/gen-k8s-secrets.sh`, then `kubectl set env deployment/backend -n fomoxa Fomoxa__Tickets__AcceptedKey__File-`.

## The database password

Postgres reads the password from the secret `fomoxa-database` only once, when its volume is empty. Changing the secret alone locks the backend out. Change it in Postgres first:

```bash
NEW=$(openssl rand -hex 16)
kubectl exec -n fomoxa deploy/postgres -- psql -U postgres -c "alter user postgres password '$NEW'"
printf %s "$NEW" > deploy/secrets/database/password
kubectl create secret generic fomoxa-database -n fomoxa \
    --from-file=password=deploy/secrets/database/password \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/backend -n fomoxa
```

`deploy/compose.yaml`, used only for local development, has the fixed password `localdb` and listens only on `127.0.0.1`.
