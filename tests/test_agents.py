from src.agents import hr_specialist_node, finance_specialist_node, it_specialist_node


def test_specialists() -> None:
    print("--- Testing HR Agent ---")
    hr_res = hr_specialist_node({"user_request": "How many vacation days do I get after two years?"})
    print(hr_res["agent_findings"][0]["analysis"])
    print("Citations:", hr_res["agent_findings"][0]["citations"], "\n")

    print("--- Testing Finance Agent ---")
    fin_res = finance_specialist_node(
        {"user_request": "Can I reimburse a travel claim with 420 dollars hotel for 2 nights, 110 dollars meals, and 85 dollars transport?"}
    )
    print(fin_res["agent_findings"][0]["analysis"])
    print("Requires HR Cross-Check:", fin_res["requires_hr_crosscheck"], "\n")

    print("--- Testing IT Support Agent ---")
    it_res = it_specialist_node({"user_request": "I cannot log in to the VPN from home."})
    print(it_res["agent_findings"][0]["analysis"])
    print("Citations:", it_res["agent_findings"][0]["citations"], "\n")


if __name__ == "__main__":
    test_specialists()
