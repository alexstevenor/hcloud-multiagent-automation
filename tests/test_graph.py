import time
from src.graph import run_workflow


def test_end_to_end() -> None:
    scenarios = [
        ("HR Scenario", "How many vacation days do I get after two years?"),
        ("Finance + HR Cross-Check Scenario", "Can my travel claim of 420 dollars hotel for 2 nights, 110 dollars meals, and 85 dollars transport be reimbursed?"),
        ("IT Scenario", "My email password expired and I am locked out."),
        ("Unclear Scenario", "Help me with my form."),
        ("Unanswerable Policy Scenario", "Can the company pay for my pet iguana's dental surgery?"),
    ]

    for label, prompt in scenarios:
        print("=" * 70)
        print(f"SCENARIO: {label}")
        print(f"PROMPT:   {prompt}")
        start = time.time()
        result = run_workflow(prompt)
        elapsed = round(time.time() - start, 2)

        print(f"TIME:     {elapsed}s")
        print(f"CATEGORY: {result.get('category')} | AGENT: {result.get('assigned_agent')}")
        if result.get("missing_info"):
            print(f"CLARIFICATION QUESTION: {result.get('clarification_question')}")
        report = result.get("final_report", {})
        print(f"STATUS:   {report.get('status')}")
        print(f"REFS:     {report.get('policy_references')}")
        print(f"BREAKDOWN:\n{report.get('breakdown')}\n")


if __name__ == "__main__":
    test_end_to_end()
