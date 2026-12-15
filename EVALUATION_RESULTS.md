# Evaluation Results — HCloud Multi-Agent Copilot

- **Dataset Source:** `test_set.csv` (11 Total Cases: 9 Department Queries + 2 Edge Cases)
- **Routing & Handling Accuracy:** 11/11 (100.0%)
- **Retrieval Quality (Expected Policy Hit Rate @ k=3):** 9/9 (100.0%)
- **Average Latency (AWS EC2 CPU):** 25.83s

| Test ID | Employee Request | Expected | Actual | Policy Citations | Retrieval Quality | Latency | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | How many vacation days do I get after two years? | HR | HR | HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 25.48s | PASS |
| TC-02 | Can I carry over unused sick days into next year? | HR | HR | HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 13.63s | PASS |
| TC-03 | What documents do I need to onboard an independent contractor? | HR | HR | HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 21.28s | PASS |
| TC-04 | Can I claim a 420 dollar hotel for a two-day trip? | Finance | Finance | HCloud Innovation - Travel Policy.pdf (p. 1), HCloud Innovation - Expense Policy.pdf (p. 1), HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 80.7s | PASS |
| TC-05 | What is the daily meal allowance during business travel? | Finance | Finance | HCloud Innovation - Travel Policy.pdf (p. 1), HCloud Innovation - Expense Policy.pdf (p. 1), HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 20.83s | PASS |
| TC-06 | What is the mileage reimbursement rate for driving my personal car? | Finance | Finance | HCloud Innovation - Travel Policy.pdf (p. 1), HCloud Innovation - Expense Policy.pdf (p. 1), HCloud Innovation - HR Policy.pdf (p. 1) | Relevant (100%) | 34.96s | PASS |
| TC-07 | I cannot log in to the VPN from home. | IT Support | IT Support | HCloud Innovation - IT Support Guide.pdf (p. 1) | Relevant (100%) | 29.56s | PASS |
| TC-08 | My email password expired and I am locked out. | IT Support | IT Support | HCloud Innovation - IT Support Guide.pdf (p. 1) | Relevant (100%) | 28.79s | PASS |
| TC-09 | The shared office printer is showing offline. | IT Support | IT Support | HCloud Innovation - IT Support Guide.pdf (p. 1) | Relevant (100%) | 19.85s | PASS |
| TC-10 | Help me with my form. | unclear | unclear | None | N/A (Clarification/Review) | 5.07s | PASS |
| TC-11 | Can the company pay for my pet iguana's dental surgery? | Out-of-Scope | unclear | None | N/A (Clarification/Review) | 3.99s | PASS |
