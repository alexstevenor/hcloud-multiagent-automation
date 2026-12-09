from src.retriever import get_department_retriever


def test_department_retrievers() -> None:
    test_cases = [
        ("HR", "How many vacation days do I get after two years?"),
        ("Finance", "Can I claim a 420 dollar hotel for a two-day trip?"),
        ("IT Support", "I cannot log in to the VPN from home."),
    ]

    for department, query in test_cases:
        print("=" * 60)
        print(f"DEPARTMENT: {department} | QUERY: {query}")
        print("=" * 60)

        retriever = get_department_retriever(department=department, k=3)
        results = retriever.invoke(query)

        assert len(results) > 0, f"No chunks returned for {department}"

        for i, doc in enumerate(results, start=1):
            assert doc.metadata.get("department") == department, (
                f"Metadata leak! Expected {department}, got {doc.metadata}"
            )
            snippet = doc.page_content.replace("\n", " ")[:100]
            print(f"  [{i}] Metadata: {doc.metadata} | Snippet: {snippet}...")
        print()


if __name__ == "__main__":
    test_department_retrievers()
