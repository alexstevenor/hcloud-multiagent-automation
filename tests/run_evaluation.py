import csv
import time
from src.graph import run_workflow


def run_eval() -> None:
    with open("test_set.csv", mode="r", encoding="utf-8") as f:
        cases = list(csv.DictReader(f))

    rows = []
    correct_routes = 0
    retrieval_hits = 0
    total_retrieval_applicable = 0
    total_time = 0.0

    for row in cases:
        tc_id = row["test_id"]
        expected_cat = row["expected_category"]
        prompt = row["query"]
        expected_doc = row["expected_doc"]

        start = time.time()
        res = run_workflow(prompt)
        elapsed = round(time.time() - start, 2)
        total_time += elapsed

        actual_cat = res.get("category", "N/A")
        refs_list = res.get("final_report", {}).get("policy_references", [])
        refs = ", ".join(refs_list) or "None"
        needs_review = res.get("needs_human_review", False)

        if expected_cat == "Out-of-Scope":
            passed = bool(needs_review)
        else:
            passed = actual_cat == expected_cat

        if passed:
            correct_routes += 1

        if expected_doc != "None":
            total_retrieval_applicable += 1
            hit = any(expected_doc in r for r in refs_list)
            if hit:
                retrieval_hits += 1
            retrieval_status = "Relevant (100%)" if hit else "Miss (0%)"
        else:
            retrieval_status = "N/A (Clarification/Review)"

        status_icon = "PASS" if passed else "FAIL"
        rows.append(
            f"| {tc_id} | {prompt} | {expected_cat} | {actual_cat} | {refs} | {retrieval_status} | {elapsed}s | {status_icon} |"
        )
        print(f"[{status_icon}] {tc_id}: expected={expected_cat}, got={actual_cat} | retrieval={retrieval_status} ({elapsed}s)")

    accuracy = round((correct_routes / len(cases)) * 100, 1)
    retrieval_rate = round((retrieval_hits / total_retrieval_applicable) * 100, 1) if total_retrieval_applicable else 100.0
    avg_time = round(total_time / len(cases), 2)

    report_md = (
        "# Evaluation Results — HCloud Multi-Agent Copilot\n\n"
        f"- **Dataset Source:** `test_set.csv` ({len(cases)} Total Cases: 9 Department Queries + 2 Edge Cases)\n"
        f"- **Routing & Handling Accuracy:** {correct_routes}/{len(cases)} ({accuracy}%)\n"
        f"- **Retrieval Quality (Expected Policy Hit Rate @ k=3):** {retrieval_hits}/{total_retrieval_applicable} ({retrieval_rate}%)\n"
        f"- **Average Latency (AWS EC2 CPU):** {avg_time}s\n\n"
        "| Test ID | Employee Request | Expected | Actual | Policy Citations | Retrieval Quality | Latency | Result |\n"
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
        + "\n".join(rows)
        + "\n"
    )

    with open("EVALUATION_RESULTS.md", "w", encoding="utf-8") as f:
        f.write(report_md)

    print("\nSaved updated evaluation table to EVALUATION_RESULTS.md")


if __name__ == "__main__":
    run_eval()
