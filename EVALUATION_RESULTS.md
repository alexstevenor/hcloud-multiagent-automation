# Evaluation Results — HCloud Multi-Agent Copilot

- **Total Test Cases:** 11 (9 Department Queries + 2 Edge Cases)
- **Routing & Handling Accuracy:** 11/11 (100.0%)
- **Average Latency (AWS EC2 CPU):** 32.25s

| Test ID | Employee Request | Expected | Actual Category | Policy Citations | Latency | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | How many vacation days do I get after two years? | HR | HR | HR_Policy.pdf (p. 1), HR_Policy.pdf (p. 2) | 9.51s | PASS |
| TC-02 | Can I carry over unused sick days into next year? | HR | HR | HR_Policy.pdf (p. 1) | 9.56s | PASS |
| TC-03 | What documents do I need to onboard an independent contractor? | HR | HR | HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | 33.03s | PASS |
| TC-04 | Can I claim a 420 dollar hotel for a two-day trip? | Finance | Finance | Travel_Policy.pdf (p. 1), Travel_Policy.pdf (p. 2), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | 114.98s | PASS |
| TC-05 | What is the daily meal allowance during business travel? | Finance | Finance | Travel_Policy.pdf (p. 1), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | 63.77s | PASS |
| TC-06 | What is the mileage reimbursement rate for driving my personal car? | Finance | Finance | Travel_Policy.pdf (p. 2), Travel_Policy.pdf (p. 1), HR_Policy.pdf (p. 2), HR_Policy.pdf (p. 1) | 43.97s | PASS |
| TC-07 | I cannot log in to the VPN from home. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1) | 25.08s | PASS |
| TC-08 | My email password expired and I am locked out. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1) | 23.36s | PASS |
| TC-09 | The shared office printer is showing offline. | IT Support | IT Support | IT_Support_Guide.pdf (p. 1), IT_Support_Guide.pdf (p. 2) | 19.11s | PASS |
| TC-10 (Edge: Vague) | Help me with my form. | unclear | unclear | None | 6.97s | PASS |
| TC-11 (Edge: Out-of-Scope) | Can the company pay for my pet iguana's dental surgery? | Out-of-Scope | unclear | None | 5.43s | PASS |
