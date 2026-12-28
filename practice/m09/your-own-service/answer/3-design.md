# 3. Design

## The data

    CREATE EXTENSION btree_gist;
    CREATE TABLE people (
        name varchar(40) PRIMARY KEY,
        token_hash char(64) NOT NULL UNIQUE,
        coordinator boolean NOT NULL DEFAULT false
    );
    CREATE TABLE rooms (name varchar(20) PRIMARY KEY);
    CREATE TABLE bookings (
        id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        room varchar(20) NOT NULL REFERENCES rooms,
        teacher varchar(40) NOT NULL REFERENCES people,
        during tstzrange NOT NULL CHECK (NOT isempty(during)),
        cancelled_at timestamptz,
        cancelled_by varchar(40) REFERENCES people,
        CONSTRAINT one_class_at_a_time
            EXCLUDE USING gist (room WITH =, during WITH &&) WHERE (cancelled_at IS NULL)
    );

The last constraint is the rule of the project: for the same room, two intervals that touch the same minute cannot both exist, unless one was cancelled. An interval includes its beginning and not its end, so 16:00 belongs only to the second class.

## The operations

| Operation | Changes |
|---|---|
| `POST /bookings` | One new row |
| `DELETE /bookings/{number}` | `cancelled_at` and `cancelled_by`. The row stays |
| `GET /days/{day}` | Nothing |
| `GET /ready` | Nothing. It asks the database for one answer |

## Decisions

### Where does the rule live?

- Options: a query before the insertion, a table with one row for each 15 minutes, or an exclusion constraint.
- Choice, and why: the constraint. The query alone lets two people pass together. The table of quarters works in any database, and needs up to 12 rows for one class.
- What it costs: it exists only in PostgreSQL, and few people know it. The comment in the migration explains it.
- What would make me change it: another database.

### Which time?

- Options: the time on the wall, or an instant with its zone.
- Choice, and why: an instant, and the page of the day converts it to the zone of the school. A person who books while travelling gets the right hour.
- What it costs: each test needs a class late in the evening, because that is where the day changes in another zone.
- What would make me change it: nothing that I can see. A second school needs its own zone in a table.

### Is a cancelled class deleted?

- Options: delete the row, or mark it.
- Choice, and why: mark it, because Tomás asked who did it.
- What it costs: every query needs `cancelled_at IS NULL`.
- What would make me change it: a rule about how long the names may be kept.

## Two at once

Two people ask for the same hour. First I trusted only the constraint, and the test showed a deadlock: each insertion waited for the other, and PostgreSQL ended one with an error that became a 500. Now each request locks the row of the room first. The second one waits there, and then receives a normal refusal. Two rooms never wait for each other.

## Who may do what, and what is private

One token for each person, and only its hash is in the table. The name of who teaches is visible to colleagues, as it was in the notebook. The name of a student has no column, and there is no free text where it could enter by accident.
