"""The fixed version of practice/m01/risks-and-unknowns/oversell.py.

It never sells more units than there are: each seller locks the row of the balance,
decides and writes the new balance in one transaction, and the others wait.

    python oversell_fixed.py
    python oversell_fixed.py --sellers 1
    python oversell_fixed.py --pause 0

It needs psycopg and the address in STOCKHOUSE_DATABASE_URL.
It creates the table oversell_experiment, and drops only that table at the end.
"""
import argparse
import os
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import psycopg

STOCK = 5


def sell(connection, start, pause):
    """Sell one unit, and say whether the seller believes that it worked."""
    start.wait(timeout=10)
    with connection.transaction():
        seen = connection.execute("SELECT quantity FROM oversell_experiment FOR UPDATE").fetchone()[0]
        time.sleep(pause)  # the seller talks to the customer
        if seen < 1:
            return False
        connection.execute("UPDATE oversell_experiment SET quantity = %s", (seen - 1,))
        return True


def main():
    parser = argparse.ArgumentParser(description="Sell each unit only once.")
    parser.add_argument("--sellers", type=int, choices=range(1, 51), default=20, metavar="1..50")
    parser.add_argument("--pause", type=float, default=0.05, help="seconds between reading and writing")
    options = parser.parse_args()
    address = os.environ["STOCKHOUSE_DATABASE_URL"].replace("+psycopg", "", 1)

    connections = []
    with psycopg.connect(address, autocommit=True, connect_timeout=3) as owner:
        owner.execute("DROP TABLE IF EXISTS oversell_experiment")
        owner.execute("CREATE TABLE oversell_experiment (quantity integer NOT NULL)")
        try:
            owner.execute("INSERT INTO oversell_experiment VALUES (%s)", (STOCK,))
            for _ in range(options.sellers):
                connections.append(psycopg.connect(address, autocommit=True, connect_timeout=3))
            start = Barrier(options.sellers)
            with ThreadPoolExecutor(options.sellers) as pool:
                sales = sum(pool.map(lambda one: sell(one, start, options.pause), connections))
            left = owner.execute("SELECT quantity FROM oversell_experiment").fetchone()[0]
        finally:
            for connection in connections:
                connection.close()
            owner.execute("DROP TABLE oversell_experiment")

    print(f"units before:          {STOCK}")
    print(f"sellers at once:       {options.sellers}")
    print(f"sales accepted:        {sales}")
    print(f"sold without stock:    {max(0, sales - STOCK)}")
    print(f"balance in the table:  {left}")


if __name__ == "__main__":
    main()
