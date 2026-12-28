# Junior Quiz

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Write your answers before you open the page of answers. Compare them exactly: a letter, true or false, or the text.

## Question 1

Marina sends a new message: "On Friday the truck left without the list of boxes, so we need a printer in North." You sort the message before you plan anything. Which sentence is a fact?

- **A.** The North warehouse needs a printer.
- **B.** The truck often leaves without its list.
- **C.** The truck left without its list on Friday.
- **D.** The service must print a list for each truck.

## Question 2

The sample data has 3 products and 2 warehouses. The table `balances` has three rows: 25 lamps in North, 0 lamps in South and 65 cables in North. Which number appears in the column `stored`?

```sql
SELECT count(*) AS lines, count(b.quantity) AS stored
FROM products AS p
CROSS JOIN warehouses AS w
LEFT JOIN balances AS b ON b.product_id = p.id AND b.warehouse_id = w.id;
```

## Question 3

Once a month, someone counts the shelves of a warehouse. Marina wants to keep every count, with its date and its person, and to compare them later. Which operation records a new count?

- **A.** `POST /counts`, which answers 201 with the new count
- **B.** `PUT /warehouses/NORTH/count`, which answers 200 with the count
- **C.** `GET /counts/new`, which answers 200 with the new count
- **D.** `POST /updateWarehouseCount`, which answers 200 with "ok"

## Question 4

These two statements run in PostgreSQL. True or false: the second one is refused, because `NULL` is not a number that is at least zero.

```sql
CREATE TEMP TABLE shelf (units integer CHECK (units >= 0));
INSERT INTO shelf VALUES (NULL);
```

- True
- False

## Question 5

To save time, a colleague raises `HTTPException(404)` of FastAPI inside a function of `app/catalog.py`. The routes answer as before. Tomorrow, a command of the terminal will call the same function. What is the problem?

- **A.** The command cannot import the file, because FastAPI only works inside a server.
- **B.** The transaction is not undone, because the exception belongs to another library.
- **C.** The answer gets slower, because the exception crosses one more layer of the service.
- **D.** The command receives an answer of HTTP, when it only needs to know what is missing.

## Question 6

The table `products` has 3 rows. In `app/database.py`, `transaction` opens a transaction, commits at the end and undoes everything when an exception crosses it. How many rows does the table have after this code?

```python
for sku in ("PLUG-3", "FUSE-5"):
    try:
        with transaction(engine) as session:
            session.execute(insert(Product).values(sku=sku, name="New"))
            if sku == "FUSE-5":
                raise Refusal("Not this one.")
    except Refusal:
        pass
```

## Question 7

Each warehouse has its opening hours, which may change from one day of the week to another. A warehouse opens once a day. The table has `warehouse_id`, `weekday`, `opens_at` and `closes_at`. Which primary key lets the database refuse two different hours for the same day?

- **A.** Only `warehouse_id`
- **B.** The pair `warehouse_id` and `weekday`
- **C.** A new column `id`, created by the database
- **D.** The three columns `warehouse_id`, `weekday` and `opens_at`

## Question 8

Many logins are being refused, and the team wants a line in the log for each one. Which fields may the line have without the risk of keeping a secret?

- **A.** The time, the route and the text sent in `username`
- **B.** The time, the route, the status and the request number
- **C.** The time, the route and the first 4 letters of the password
- **D.** The time, the route and the whole body, in level `debug`

## Question 9

A truck takes from 1 to 40 boxes. Two mistakes are easy to make in the code: writing `< 40` in place of `<= 40`, or typing 41 as the limit. Which pair of quantities in a test notices both mistakes?

- **A.** 1, accepted, and 100, refused
- **B.** 39, accepted, and 40, accepted
- **C.** 41, refused, and 42, refused
- **D.** 40, accepted, and 41, refused

## Question 10

The seller whose `id` is 2 says: "I tried to deliver a reservation and the screen said that the service failed." These are the lines of the log, shortened. Which request number leads to the failure of this person?

```json
{"level": "info", "event": "request", "request": "c41a90be77d3520f", "route": "/reservations/{id}/deliver", "status": 409, "user": 2}
{"level": "error", "event": "defect", "request": "08d6f21b9ae4c375", "error": "KeyError"}
{"level": "error", "event": "request", "request": "08d6f21b9ae4c375", "route": "/reservations/{id}/deliver", "status": 500, "user": 3}
{"level": "error", "event": "defect", "request": "5e0b7c93d1f2486a", "error": "KeyError"}
{"level": "error", "event": "request", "request": "5e0b7c93d1f2486a", "route": "/reservations/{id}/deliver", "status": 500, "user": 2}
{"level": "info", "event": "request", "request": "b7f35c08e2196ad4", "route": "/movements", "status": 201, "user": 2}
```

## Question 11

The image of Stockhouse starts and answers. Someone runs the tests inside it with `docker compose run --rm api python -m pytest` and reads `No module named pytest`. What does this mean?

- **A.** The image is right: it has only what the service needs to run.
- **B.** The image is old: it must be built again with `--no-cache`.
- **C.** The user is wrong: without root, Python does not see the packages.
- **D.** The list is wrong: `pytest` is missing in `runtime.txt`.

## Question 12

Marina wants to see what is set aside. You write the requirement for the next version. Which sentence can a person who does not know you check with yes or no?

- **A.** "The list of open reservations is simple and shows what matters to the seller."
- **B.** "The list of open reservations uses an index, so it opens as fast as possible."
- **C.** "A seller sees the open reservations of a product, with the reference of each one."
- **D.** "A seller manages the reservations of a product in a complete and practical way."

---

[Guide](../../README.md) · [Answers](../../quizzes/junior/answers/README.md)
