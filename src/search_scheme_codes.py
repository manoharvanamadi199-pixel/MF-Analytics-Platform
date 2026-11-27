
import requests

search_terms = [
    "HDFC",
    "HDFC Top 100 Fund",
    "SBI",
    "SBI Large Cap",
    "SBI Bluechip Fund",
    "Axis",
    "Axis Large Cap",
    "Axis Bluechip Fund",
    "Kotak",
    "Kotak Large Cap",
    "Kotak Bluechip Fund"
]

url = "https://api.mfapi.in/mf/search"

for term in search_terms:

    print("\n" + "=" * 75)
    print("SEARCHING:", term)
    print("=" * 75)

    try:
        response = requests.get(
            url,
            params={"q": term},
            timeout=30
        )

        response.raise_for_status()
        results = response.json()

        if not results:
            print("No results found.")
            continue

        for item in results[:20]:
            print(
                f"Code: {item.get('schemeCode')} | "
                f"Name: {item.get('schemeName')}"
            )

    except requests.RequestException as error:
        print("API error:", error)

print("\nAll searches completed.")
