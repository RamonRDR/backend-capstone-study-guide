# Your Own Service: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

Un ejemplo completo: las salas de una pequeña escuela de música. La escuela y las personas son inventadas. El servicio se construyó de verdad para escribir estos documentos, en un archivo de 75 líneas con 65 líneas de pruebas, y toda salida en ellos es real. La demostración se ensayó con esas peticiones, y nunca se presentó a un público. El código no está aquí, porque el tuyo no debe parecerse a él. El archivo que crea sus tablas está en el diseño. Abajo ves en qué se convirtió cada plantilla; abre los enlaces para leer los documentos completos.

[`1-request.md`](../../../practice/m09/your-own-service/answer/1-request.md)

```diff
@@ -3,15 +3,26 @@
 ## What the person said
 
-TODO: their own words, also the parts that are confused.
+Tomás coordinates the Clave Music School: ten rooms, two people who teach at the drums, and many others.
+
+> We write the rooms in a notebook at the reception. On Tuesday, Lia and Bruno arrived with their students at the same door at the same time, and both were in the notebook. I want an app where the students book and pay, and where I see the reports.
 
 ## Questions that I asked, and the answers
 
-TODO
+| Question | Answer |
+|---|---|
+| How were both in the notebook? | Lia wrote 15:00 to 16:00. Bruno called from home, and someone wrote 15:45 on the next page |
+| Who books a room? | Only the people who teach. The students never did |
+| Does a class ever begin at 16:00 when another ends at 16:00? | Always. Nobody needs a pause |
+| Who may take a class out of the notebook? | Whoever teaches it, and I. I want to know who did it |
+| What do you look at first in the morning? | The page of the day, room by room |
+| What happens if this stops working for one hour? | We go back to the notebook, but we need to know what was booked today |
 
 ## What they do today without the service
 
-TODO
+One notebook, one pencil, and the telephone. It works on most days, and nobody can say how often it fails.
 
 ## What will be different when it works
 
-TODO: something that the person can see, and not a technology.
+Nobody stands at an occupied door. Whoever tries to book sees at once who has the room and until when.
+
+Payments and reports were in the first sentence, and in none of the answers. They wait.
```

[`2-requirements.md`](../../../practice/m09/your-own-service/answer/2-requirements.md)

```diff
@@ -3,5 +3,5 @@
 ## The rule that can never be broken
 
-TODO: one sentence.
+Two classes never occupy the same room at the same time.
 
 ## What each person can do
@@ -9,15 +9,30 @@
 | Number | Who | Can | Example with real values |
 |---:|---|---|---|
-| 1 | TODO | | |
+| 1 | Teacher | Book a room, with a beginning and a number of minutes | Lia, drums, 5 March, 15:00, 60 minutes |
+| 2 | Teacher | Begin when another class ends | Bruno, drums, 16:00, on the same day |
+| 3 | Teacher | Cancel their own class | Lia cancels, and 15:00 is free again |
+| 4 | Coordinator | Cancel any class, and the service keeps who did it | Tomás cancels the class of Lia |
+| 5 | Both | See one day, room by room, in the time of the school | 5 March: drums, 16:00 to 17:00, Bruno |
 
 ## What is refused, and what the person reads
 
-TODO
+| Case | Answer |
+|---|---|
+| The room is occupied, even for one minute | 409, "lia has the room until 16:00." |
+| Before 8:00, after 22:00, or a length that is not 15 to 180 minutes in steps of 15 | 422, with the reason |
+| A room that does not exist | 404 |
+| Cancelling the class of another person | 403 |
+| Nobody logged in | 401, also for reading |
 
 ## Qualities, with a number
 
-TODO: how much data, how fast, how much can be lost.
+- Ten rooms with 12 classes a day are less than 45,000 classes in a year. The page of the day answers in less than 200 ms with two years of them.
+- At most one day of bookings can be lost, and the school can be working again in one hour.
+- The service keeps the name of who teaches, and nothing about the students.
 
 ## What is not in this version
 
-TODO: each item with a reason.
+- **Payments.** Nobody has a problem with them today, and an error there costs much more than an error here.
+- **Bookings by students.** Tomás said that they never did it.
+- **Classes that repeat every week.** This one will be missed. It comes second, because it needs an answer to "what if one of the weeks is occupied?".
+- **Reports.** The data is kept, so that they can be made later.
```

[`3-design.md`](../../../practice/m09/your-own-service/answer/3-design.md)

```diff
@@ -3,24 +3,61 @@
 ## The data
 
-TODO: the tables, and which rule each one guards.
+    CREATE EXTENSION btree_gist;
+    CREATE TABLE people (
+        name varchar(40) PRIMARY KEY,
+        token_hash char(64) NOT NULL UNIQUE,
+        coordinator boolean NOT NULL DEFAULT false
+    );
+    CREATE TABLE rooms (name varchar(20) PRIMARY KEY);
+    CREATE TABLE bookings (
+        id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
+        room varchar(20) NOT NULL REFERENCES rooms,
+        teacher varchar(40) NOT NULL REFERENCES people,
+        during tstzrange NOT NULL CHECK (NOT isempty(during)),
+        cancelled_at timestamptz,
+        cancelled_by varchar(40) REFERENCES people,
+        CONSTRAINT one_class_at_a_time
+            EXCLUDE USING gist (room WITH =, during WITH &&) WHERE (cancelled_at IS NULL)
+    );
+
+The last constraint is the rule of the project: for the same room, two intervals that touch the same minute cannot both exist, unless one was cancelled. An interval includes its beginning and not its end, so 16:00 belongs only to the second class.
 
 ## The operations
 
-TODO: method, path, and what changes.
+| Operation | Changes |
+|---|---|
+| `POST /bookings` | One new row |
+| `DELETE /bookings/{number}` | `cancelled_at` and `cancelled_by`. The row stays |
+| `GET /days/{day}` | Nothing |
+| `GET /ready` | Nothing. It asks the database for one answer |
 
 ## Decisions
 
-### TODO: the question
+### Where does the rule live?
 
-- Options:
-- Choice, and why:
-- What it costs:
-- What would make me change it:
+- Options: a query before the insertion, a table with one row for each 15 minutes, or an exclusion constraint.
+- Choice, and why: the constraint. The query alone lets two people pass together. The table of quarters works in any database, and needs up to 12 rows for one class.
+- What it costs: it exists only in PostgreSQL, and few people know it. The comment in the migration explains it.
+- What would make me change it: another database.
+
+### Which time?
+
+- Options: the time on the wall, or an instant with its zone.
+- Choice, and why: an instant, and the page of the day converts it to the zone of the school. A person who books while travelling gets the right hour.
+- What it costs: each test needs a class late in the evening, because that is where the day changes in another zone.
+- What would make me change it: nothing that I can see. A second school needs its own zone in a table.
+
+### Is a cancelled class deleted?
+
+- Options: delete the row, or mark it.
+- Choice, and why: mark it, because Tomás asked who did it.
+- What it costs: every query needs `cancelled_at IS NULL`.
+- What would make me change it: a rule about how long the names may be kept.
 
 ## Two at once
 
-TODO: who can arrive together, and where they wait.
+Two people ask for the same hour. First I trusted only the constraint, and the test showed a deadlock: each insertion waited for the other, and PostgreSQL ended one with an error that became a 500. Now each request locks the row of the room first. The second one waits there, and then receives a normal refusal. Two rooms never wait for each other.
 
 ## Who may do what, and what is private
 
-TODO
+One token for each person, and only its hash is in the table. The name of who teaches is visible to colleagues, as it was in the notebook. The name of a student has no column, and there is no free text where it could enter by accident.
```

[`4-plan.md`](../../../practice/m09/your-own-service/answer/4-plan.md)

```diff
@@ -3,13 +3,24 @@
 ## Slices
 
+Each line ends with something that works, from the request to the table.
+
 | Order | At the end, the person can | Proof |
 |---:|---|---|
-| 1 | TODO | |
+| 1 | Book a room, and be refused when it is occupied | The test of the overlap, and the one of two at once |
+| 2 | See the day | A class at 21:00 appears in the right day |
+| 3 | Log in, and cancel with the right rules | A colleague receives 403, and the class is still there |
+| 4 | Use it in the school | A copy of the data was restored, and `/ready` says 503 without the database |
+| 5 | Watch the demonstration | One rehearsal with the clock |
+
+The login is third, and not first. Until then the service runs only on my machine, with invented names.
 
 ## The biggest risk, and how I look at it first
 
-TODO
+I had never used an exclusion constraint. So the first slice is the difficult one, and not the easy one. If it had not worked, I would have changed the design in the first days, with little to throw away.
 
 ## What I cut first if the time ends
 
-TODO
+1. The length in steps of 15 minutes. Any length would do.
+2. Cancelling by the teacher. The coordinator can do it for everyone.
+
+The rule, the login and the copy of the data are never cut. Without one of them there is no delivery, only a delay.
```

[`5-tests.md`](../../../practice/m09/your-own-service/answer/5-tests.md)

```diff
@@ -5,11 +5,30 @@
 | Requirement | Test | Seen failing? |
 |---|---|---|
-| TODO | | |
+| The rule | Two classes never share a room | |
+| The rule, in the table | The table refuses an overlap even without the service | |
+| The rule, two at once | Of two requests at once, one wins | Yes, with a deadlock |
+| 2 | One class may begin when another ends, before or after | |
+| Rooms are independent | The same hour in another room is free | |
+| 3 and 4 | Cancelling gives the hour back and keeps who did it | |
+| Refusals | A teacher does not cancel the class of another | |
+| Refusals | A class outside the hours or the limits is refused, four cases | |
+| Refusals | An unknown room is not found, and without a login nothing answers | |
+| 5 | The day is the one of the school | |
+| Delivery | A service without its database says so | |
+
+The test of two at once does not depend on luck. It holds the row of the room, waits until both requests are blocked, and then lets them go. It passed 20 times in 20.
+
+An empty cell says that I did not see that test fail. It is a debt, and the review says so.
 
 ## Result
 
-TODO: the command and the real output.
+    python -m pytest -q
+    15 passed in 0.98s
+
+With 96,576 classes in the table, the page of one day took 19 ms, the median of 50 requests on my machine.
 
 ## What no test covers
 
-TODO
+- Two people who cancel the same class at the same moment. The first name stays, by reading the code.
+- A network that falls after the booking and before the answer. The person sees their own name in the refusal, and that is acceptable in this version.
+- A phone. Nobody opened the page of the day on a small screen, because there is no page yet, only the API.
```

[`6-delivery.md`](../../../practice/m09/your-own-service/answer/6-delivery.md)

```diff
@@ -3,19 +3,28 @@
 ## Where it runs, and what it needs
 
-TODO
+One computer at the reception, with the service, PostgreSQL 17 and a proxy with HTTPS. The address of the database is in `CLAVE_DATABASE_URL`, and never in the repository. The extension `btree_gist` comes with PostgreSQL, but the database needs to create it once.
 
 ## Steps to deliver, with a proof after each one
 
-TODO
+1. Copy the data. Proof: the file exists and is not empty.
+2. Create or change the tables. Proof: the command ends without an error.
+3. Start the new version. Proof: `GET /ready` answers 200.
+4. Book a class at 8:00 of a distant Sunday, see it in the day, and cancel it. Proof: 201, one line, 204.
+
+It is done on a Monday at 7:00, before the first class, with the notebook still on the table.
 
 ## How to go back
 
-TODO
+Start the previous version. The first delivery has no previous version: the way back is the notebook. For that reason, the page of the day is printed every morning during the first two weeks.
 
 ## Copy of the data, and the day when I restored it
 
-TODO: the command, the real result, and how much can be lost.
+    pg_dump -Fc clave > clave.dump
+    createdb clave_restored
+    pg_restore -d clave_restored clave.dump
+
+I restored it before the delivery, in another database, with 96,578 rows of bookings: the same number came back, and the three steps took 6.5 seconds. The copy is made every night and goes to another machine, so at most one day is lost.
 
 ## How someone knows that it stopped
 
-TODO
+The computer of the reception asks for `/ready` every minute and shows a red mark after three failures. Without the database it answers 503. The person at the reception opens the printed page, and calls the number that is written on it.
```

[`7-demonstration.md`](../../../practice/m09/your-own-service/answer/7-demonstration.md)

```diff
@@ -3,5 +3,5 @@
 ## Who watches, and what they must believe at the end
 
-TODO
+Tomás, Lia and Bruno. At the end they must believe one thing: what happened on that Tuesday cannot happen again.
 
 ## Script
@@ -9,11 +9,22 @@
 | Minute | What they learn | What I do |
 |---:|---|---|
-| 0 | TODO | |
+| 0 | Why we are here | Tell the story of that Tuesday in two sentences |
+| 1 | Booking is simple | Lia books the drums from 15:00 to 16:00: 201 |
+| 2 | The same mistake is refused | Bruno asks for 15:45: "lia has the room until 16:00." |
+| 3 | A normal day still works | Bruno asks for 16:00: 201 |
+| 4 | Nobody touches the class of another | Bruno tries to cancel the class of Lia: 403 |
+| 5 | The coordinator can, and it is recorded | Tomás cancels it: 204. Show who did it, in the table |
+| 6 | The page of the morning | Show 5 March: only the class of Bruno, 16:00 to 17:00 |
+| 7 | It stops with honesty | Stop the database: `/ready` says 503. Show the printed page |
+| 8 | What is not there | Read the list below |
+| 9 | Questions | Write them down, and promise no date |
+
+The answers of the minutes 1 to 6 are the ones that I received in the rehearsal. The 503 comes from the test without a database, so stopping the real one is the first thing to rehearse again.
 
 ## What I say is not there
 
-TODO
+There is no screen, only the API: this is the engine, and the screen is the next step. There are no payments, no students and no classes that repeat. Each one has its reason in the requirements.
 
 ## If something fails in front of everyone
 
-TODO
+I say what I see, try once more, and go to the next line. The commands are in a file, and the data is loaded again before we start. I do not look for a cause while three people wait.
```

[`8-review.md`](../../../practice/m09/your-own-service/answer/8-review.md)

```diff
@@ -5,15 +5,21 @@
 | Point | From 0 to 2 | Evidence |
 |---|---:|---|
-| TODO | | |
+| Request | 2 | Two of the wishes were left out, and the answers of Tomás explain why |
+| The rule | 2 | It is in the table, and a test inserts without the service |
+| Proof | 1 | Only one of the tests was seen failing. The others may be weak |
+| Delivery | 1 | The copy was restored. The alarm of the reception is described, and was not tried |
+| Honesty | 2 | The three gaps of the tests and the missing screen are written |
+
+Eight of ten. The two points that are missing are the work of the next days, before the school uses it.
 
 ## What went wrong, and what I learned
 
-TODO
+I thought that the constraint was enough for two people at once. It was enough for the data and not for the people: nobody got the same room, and one of them would have read "error 500". The test found it because it made both requests wait on purpose. A normal run would have hidden it for months.
 
 ## What I would do differently
 
-TODO
+I would write the test of two at once before the design document, and not after it. The design was right about the table, wrong about the waiting, and I had already written it as a certainty.
 
 ## The next step, and only one
 
-TODO
+Plant one defect for each test, and see it fail. A second person can choose the defects without telling me. The screen comes after that, and the classes that repeat come after the screen.
```

## Verificación

El verificador, con las plantillas y después con el ejemplo:

```text
- 1-request.md: still has TODO
- 2-requirements.md: still has TODO
- 3-design.md: still has TODO
- 4-plan.md: still has TODO
- 5-tests.md: still has TODO
- 6-delivery.md: still has TODO
- 7-demonstration.md: still has TODO
- 8-review.md: still has TODO
m09/your-own-service: 8 problem(s).

m09/your-own-service: 0 problem(s).
```

El servicio del ejemplo, en Linux con PostgreSQL 17 en Docker. Las clases son en un día de 2030, para que el ejemplo no envejezca:

```text
lia books 201 {"id":1,"room":"drums","teacher":"lia"}
bruno same 409 {"detail":"lia has the room until 16:00."}
bruno after 201 {"id":3,"room":"drums","teacher":"bruno"}
bruno cancels lia 403 {"detail":"Only the teacher or the coordinator may cancel."}
tomas cancels 204
day 200 {"items":[{"id":3,"room":"drums","teacher":"bruno","starts":"16:00","ends":"17:00"}]}

15 passed in 0.98s
```

Falta el número 2 porque la petición rechazada ya lo había usado. Un hueco en los números es normal, y nadie debe contar clases por el último número.

## Decisiones

- **La primera frase no era el problema.** Tomás pidió pagos e informes. Las preguntas mostraron un cuaderno con dos páginas. Un servicio con pagos llegaría tarde, y la puerta seguiría ocupada.
- **La regla más difícil fue primero.** La [restricción de exclusión](https://www.postgresql.org/docs/17/rangetypes.html) era nueva para quien escribió. Si hubiera fallado, se habría perdido un día, y no el proyecto entero.
- **El deadlock quedó en los documentos.** Ocurrió de verdad en la primera versión del ejemplo: la restricción protegió los datos, y una de las dos personas habría recibido un 500. Un diseño que muestra dónde se equivocó convence más que uno que siempre acertó.
- **La revisión no se da un diez.** La mayoría de sus pruebas nunca se vio fallar, y lo dice. Quien lee sabe en qué confiar, y quien escribió sabe la próxima tarea.

## Lo que quedó fuera

El ejemplo no cumple todo lo que pide su propio enunciado, y tú debes hacerlo mejor. Sus tablas vinieron de un archivo SQL, y no de migraciones. No tiene `README.md`, porque nadie más lo iniciará. Sus tokens se crean a mano, y nada limita los intentos equivocados. Lo revisó solo quien lo escribió, que es el tipo más débil de revisión.

## Extensiones

1. El pedido, con las palabras nuevas de la persona y la fecha. Después los requisitos, y luego la decisión en el diseño, donde "qué me haría cambiarla" quizá ya tenga la respuesta. El código es lo último. En el ejemplo, una segunda escuela toca la decisión sobre la hora: cada sala necesita una zona horaria, y la página del día tiene que preguntar qué escuela.
2. Di la persona, el problema, la regla, la dificultad y el resultado, en ese orden: "Una escuela de música reservó dos clases en una sala. Mi servicio lo hace imposible, y la base de datos protege la regla. Dos peticiones a la vez me dieron un deadlock, así que ahora esperan en la sala. Quince pruebas, y una copia que restauré." No enumeres las herramientas. Espera por "¿por qué no una consulta simple antes de la inserción?", porque la respuesta es la mejor parte del proyecto.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
