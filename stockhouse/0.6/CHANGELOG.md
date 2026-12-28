# Changelog

What changes for whoever uses or runs the service. Before 1.0, a version may break the contract, and this page says so.

## 0.6.0, 2026-12-28

- The service runs from an image, without root, and `docker compose up --build --detach --wait` starts everything.
- **Whoever runs it must act:** the public practice password is accepted only with `STOCKHOUSE_ENVIRONMENT=practice`. Without that word, the service stops at startup.
- The address of the database may come from a file, in `STOCKHOUSE_DATABASE_URL_FILE`.
- The sample people can no longer enter an environment that is not for practice.
- Several copies may start the migrations together: they run one at a time.
- No operation of the API changed.

## 0.5.0, 2026-12-28

- No change for whoever uses it. The promise of the API is now in `contract.json`.

## 0.4.0, 2026-12-28

- **Breaking:** every operation of the stock asks for a login. Only a manager corrects, and adds products and warehouses.
- **Breaking:** unknown fields, numbers between quotes and very large values are refused.
- A manager sees who made each movement.

## 0.3.0, 2026-12-28

- Movements, transfers, reservations and lists. A repeated request with the same `Idempotency-Key` changes the stock once.
