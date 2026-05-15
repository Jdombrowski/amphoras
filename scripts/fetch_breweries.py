"""Single extraction run against the Open Brewery DB API."""

import json
import sys
from collections import Counter

sys.path.insert(0, ".")

from extractors.brewery_api import BreweryApiExtractor


def main() -> None:
    extractor = BreweryApiExtractor(per_page=50)
    records = extractor.run()

    print(f"\nFetched {len(records)} breweries from {extractor.source}\n")

    by_type = Counter(r.get("brewery_type") for r in records)
    print("By type:")
    for brewery_type, count in by_type.most_common():
        print(f"  {brewery_type:<20} {count}")

    print("\nSample (first 5):")
    for r in records[:5]:
        name = r.get("name", "—")
        city = r.get("city", "—")
        state = r.get("state_province", "—")
        btype = r.get("brewery_type", "—")
        print(f"  {name} | {btype} | {city}, {state}")


if __name__ == "__main__":
    main()
