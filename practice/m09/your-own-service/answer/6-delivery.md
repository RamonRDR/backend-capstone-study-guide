# 6. Delivery

## Where it runs, and what it needs

One computer at the reception, with the service, PostgreSQL 17 and a proxy with HTTPS. The address of the database is in `CLAVE_DATABASE_URL`, and never in the repository. The extension `btree_gist` comes with PostgreSQL, but the database needs to create it once.

## Steps to deliver, with a proof after each one

1. Copy the data. Proof: the file exists and is not empty.
2. Create or change the tables. Proof: the command ends without an error.
3. Start the new version. Proof: `GET /ready` answers 200.
4. Book a class at 8:00 of a distant Sunday, see it in the day, and cancel it. Proof: 201, one line, 204.

It is done on a Monday at 7:00, before the first class, with the notebook still on the table.

## How to go back

Start the previous version. The first delivery has no previous version: the way back is the notebook. For that reason, the page of the day is printed every morning during the first two weeks.

## Copy of the data, and the day when I restored it

    pg_dump -Fc clave > clave.dump
    createdb clave_restored
    pg_restore -d clave_restored clave.dump

I restored it before the delivery, in another database, with 96,578 rows of bookings: the same number came back, and the three steps took 6.5 seconds. The copy is made every night and goes to another machine, so at most one day is lost.

## How someone knows that it stopped

The computer of the reception asks for `/ready` every minute and shows a red mark after three failures. Without the database it answers 503. The person at the reception opens the printed page, and calls the number that is written on it.
