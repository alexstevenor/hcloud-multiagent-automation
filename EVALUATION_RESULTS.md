# Evaluation Results — HCloud Multi-Agent Copilot

- **Dataset Source:** `test_set.csv` (11 Total Cases: 9 Department Queries + 2 Edge Cases)
- **Routing & Handling Accuracy:** 11/11 (100.0%)
- **Retrieval Quality (Expected Policy Hit Rate @ k=3):** 9/9 (100.0%)
- **Average Latency (AWS EC2 CPU):** 32.25s

| Test ID | Employee Request | Expected | Actual | Policy Citations | Retrieval Quality | Latency | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | How many vacation days do I get after two years? | HR | HR | HR_Policy.pdf (p. 1), HR_Policy.pdf (p. 2) | Relevant (100%) | 9.51s | PASS |
| TC-02 | Can I carry over unused sick days into next year? | HR | HR | HR_Policy.pdf (p. 1) | Relevant (100%) | 9.56s | PASS |
| TC-03 | What documents do I need to onboard an independent contractor? | HR | HR | HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | Relevant (100%) | 33.03s | PASS |
| TC-04 | Can I claim a 420 dollar hotel for a two-day trip? | Finance | Finance | Travel_Policy.pdf (p. 1), Travel_Policy.pdf (p. 2), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | Relevant (100%) | 114.98s | PASS |
| TC-05 | What is the daily meal allowance during business travel? | Finance | Finance | Travel_Policy.pdf (p. 1), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | Relevant (100%) | 63.77s | PASS |
| TC-06 | What is the mileage reimbursement rate for driving my personal car? | Finance | Finance | Travel_Policy.pdf (p. 2), Travel_Policy.pdf (p. 1), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | Relevant (100%) | 43.97s | PASS |
| TC-07 | I cannot log in to the VPN from home. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1) | Relevant (100%) | 25.08s | PASS |
| TC-08 | My email password expired and I am locked out. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1) | Relevant (100%) | 23.36s | PASS |
| TC-09 | The shared office printer is showing offline. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1), IT_Support_Guide.pdf (p. 2) | Relevant (100%) | 19.11s | PASS |
| TC-10 | Help me with my form. | unclear | unclear | None | N/A (Clarification Triggered) | 6.97s | PASS |
| TC-11 | Can the company pay for my pet iguana's dental surgery? | Out-of-Scope | unclear | None | N/A (Review Flagged) | 5.43s | PASS |
