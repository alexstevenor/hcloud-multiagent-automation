import time
from src.graph import run_workflow

EVAL_CASES = [
    ("TC-01", "HR", "How many vacation days do I get after two years?", "HR"),
    ("TC-02", "HR", "Can I carry over unused sick days into next year?", "HR"),
    ("TC-03", "HR", "What documents do I need to onboard an independent contractor?", "HR"),
    ("TC-04", "Finance", "Can I claim a 420 dollar hotel for a two-day trip?", "Finance"),
    ("TC-05", "Finance", "What is the daily meal allowance during business travel?", "Finance"),
    ("TC-06", "Finance", "What is the mileage reimbursement rate for driving my personal car?", "Finance"),
    ("TC-07", "IT Support", "I cannot log in to the VPN from home.", "IT Support"),
    ("TC-08", "IT Support", "My email password expired and I am locked out.", "IT Support"),
    ("TC-09", "IT Support", "The shared office printer is showing offline.", "IT Support"),
    ("TC-10 (Edge: Vague)", "unclear", "Help me with my form.", "unclear"),
    ("TC-11 (Edge: Out-of-Scope)", "Out-of-Scope", "Can the company pay for my pet iguana's dental surgery?", "Review Flagged"),
]


def run_eval() -> None:
    rows = []
    correct_routes = 0
    total_time = 0.0

    for tc_id, expected_cat, prompt, expected_behavior in EVAL_CASES:
        start = time.time()
        res = run_workflow(prompt)
        elapsed = round(time.time() - start, 2)
        total_time += elapsed

        actual_cat = res.get("category", "N/A")
        refs = ", ".join(res.get("final_report", {}).get("policy_references", [])) or "None"
        needs_review = res.get("needs_human_review", False)

        if expected_cat == "Out-of-Scope":
            passed = bool(needs_review)
        else:
            passed = actual_cat == expected_cat

        if passed:
            correct_routes += 1

        status_icon = "PASS" if passed else "FAIL"
        rows.append(
            f"| {tc_id} | {prompt} | {expected_cat} | {actual_cat} | {refs} | {elapsed}s | {status_icon} |"
        )
        print(f"[{status_icon}] {tc_id}: expected={expected_cat}, got={actual_cat} ({elapsed}s)")

    accuracy = round((correct_routes / len(EVAL_CASES)) * 100, 1)
    avg_time = round(total_time / len(EVAL_CASES), 2)

    report_md = (
        "# Evaluation Results — HCloud Multi-Agent Copilot\n\n"
        f"- **Total Test Cases:** {len(EVAL_CASES)} (9 Department Queries + 2 Edge Cases)\n"
        f"- **Routing & Handling Accuracy:** {correct_routes}/{len(EVAL_CASES)} ({accuracy}%)\n"
        f"- **Average Latency (AWS EC2 CPU):** {avg_time}s\n\n"
        "| Test ID | Employee Request | Expected | Actual Category | Policy Citations | Latency | Result |\n"
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
        + "\n".join(rows)
        + "\n"
    )

    with open("EVALUATION_RESULTS.md", "w", encoding="utf-8") as f:
        f.write(report_md)

    print("\nSaved full evaluation table to EVALUATION_RESULTS.md")


if __name__ == "__main__":
    run_eval()
