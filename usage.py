import requests
import json

BASE_URL = "http://localhost:8000"


def print_response(title, status_code, response_data):
    """Helper to print response details."""
    print(f"\n--- {title} ---")
    print(f"Status: {status_code}")
    print(f"Response: {json.dumps(response_data, indent=2)}")


def test_endpoint(path, method="GET", params=None, stream=False, headers=None):
    url = f"{BASE_URL}/{path}"
    try:
        if method == "GET":
            response = requests.get(url, params=params, stream=stream, headers=headers)
        else:
            raise ValueError(f"Unsupported method: {method}")
        return response
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Error: Could not connect to {url}.")
        print("   Make sure the server is running on http://localhost:8000")
        print("   Start the server with: python -m src.main")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error while testing {url}: {type(e).__name__}: {e}")
        exit(1)


def test_health():
    response = test_endpoint("health")
    print_response("Health Endpoint", response.status_code, response.json())


def test_root():
    response = test_endpoint("")
    print_response("Root Endpoint", response.status_code, response.json())


def test_stats():
    response = test_endpoint("stats")
    if response.status_code == 200:
        stats = response.json()
        print("\n--- Statistics Endpoint ---")
        print(f"Status: {response.status_code}")
        print(f"Collection: {stats.get('collection_name')}")
        print(f"Total Documents: {stats.get('total_documents')}")
        print(f"Embedding Model: {stats.get('embedding_model')}")
        print(f"Vector Size: {stats.get('vector_size')}")
        print(f"Status: {stats.get('status')}")
    else:
        print_response("Statistics Endpoint", response.status_code, response.json())


def test_search():
    print("\n--- Search Endpoint ---")
    queries = [
        "e-commerce revenue growth in Europe",
        "social media user adoption Asia",
        "healthcare market trends 2024",
    ]

    for query in queries:
        print(f"\nSearching for: '{query}'")
        response = test_endpoint("find", params={"query": query, "limit": 2})

        if response.status_code == 200:
            data = response.json()
            print(f"Found {data['total_results']} results:")
            for i, result in enumerate(data["results"], 1):
                item = result["item"]
                print(f"  {i}. {item['title']}")
                print(f"     Score: {result['similarity_score']:.3f}")
                print(f"     Subject: {item['subject']}")
                print(f"     Date: {item['date'][:10]}")
        else:
            print(f"Error: {response.status_code} - {response.text}")


def test_stream_search():
    print("\n--- Streaming Search Endpoint ---")
    query = "technology market share global"
    print(f"Streaming results for: '{query}' (100ms delay per item)\n")

    response = test_endpoint(
        "stream/find",
        params={"query": query, "limit": 3},
        stream=True,
        headers={"Accept": "application/x-ndjson"},
    )

    if response.status_code != 200:
        print(f"Error: {response.status_code} - {response.text}")
        return

    try:
        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode("utf-8"))
                    if data.get("type") == "error":
                        print(f"  Error: {data.get('message')}")
                    else:
                        item = data["item"]
                        print(f"  [{data['index']}/{data['total']}] {item['title']}")
                        print(f"       Score: {data['similarity_score']:.3f}")
                        print(f"       Subject: {item['subject']}")
                except json.JSONDecodeError as e:
                    print(f"  Failed to parse line: {line.decode('utf-8')}. Error: {e}")
                except KeyError as e:
                    print(f"  Missing field: {e}. Data: {data}")
    except requests.exceptions.ChunkedEncodingError:
        print("  Stream finished.")
    except Exception as e:
        print(f"  Streaming error: {type(e).__name__}: {e}")


def test_search_edge_cases():
    print("\n--- Search Edge Cases ---")

    print("\n  Empty query:")
    response = test_endpoint("find", params={"query": ""})
    print(f"    Status: {response.status_code} (Expected: 422)")

    print("\n  Invalid limit (0):")
    response = test_endpoint("find", params={"query": "test", "limit": 0})
    print(f"    Status: {response.status_code} (Expected: 422)")

    print("\n  Limit too high (51):")
    response = test_endpoint("find", params={"query": "test", "limit": 51})
    print(f"    Status: {response.status_code} (Expected: 422)")


if __name__ == "__main__":
    print("=" * 30)
    print("Statista API Demo")
    print("=" * 30)

    test_root()
    test_health()
    test_stats()
    test_search()
    test_stream_search()
    test_search_edge_cases()

    print("\n" + "=" * 30)
    print("✅ Demo Complete!")
    print(f"Interactive API docs: {BASE_URL}/docs")
    print("=" * 30)
