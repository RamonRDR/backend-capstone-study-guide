# 8. Review

## The rubric, with evidence

| Point | From 0 to 2 | Evidence |
|---|---:|---|
| Request | 2 | Two of the wishes were left out, and the answers of Tomás explain why |
| The rule | 2 | It is in the table, and a test inserts without the service |
| Proof | 1 | Only one of the tests was seen failing. The others may be weak |
| Delivery | 1 | The copy was restored. The alarm of the reception is described, and was not tried |
| Honesty | 2 | The three gaps of the tests and the missing screen are written |

Eight of ten. The two points that are missing are the work of the next days, before the school uses it.

## What went wrong, and what I learned

I thought that the constraint was enough for two people at once. It was enough for the data and not for the people: nobody got the same room, and one of them would have read "error 500". The test found it because it made both requests wait on purpose. A normal run would have hidden it for months.

## What I would do differently

I would write the test of two at once before the design document, and not after it. The design was right about the table, wrong about the waiting, and I had already written it as a certainty.

## The next step, and only one

Plant one defect for each test, and see it fail. A second person can choose the defects without telling me. The screen comes after that, and the classes that repeat come after the screen.
