# fmt: off
#requirements:
#acedatacloud==2026.11.29.0
# fmt: on

from typing import Literal, TypedDict

from acedatacloud import AceDataCloud


class ace_data_cloud(TypedDict):
    token: str


def main(
    search_connection: ace_data_cloud,
    query: str,
    search_type: Literal[
        "search", "images", "news", "maps", "places", "videos"
    ] = "search",
    number: int = 10,
    page: int = 1,
    country: str | None = None,
    language: str | None = None,
) -> dict:
    """Run one Google Search request and return the service's response."""
    token = search_connection["token"].strip()
    query = query.strip()
    if not token:
        raise ValueError(
            "Select an Ace Data Cloud resource with a Google Search API key."
        )
    if not query or len(query) > 2048:
        raise ValueError("Enter a query of 1 to 2048 characters.")
    if search_type not in {"search", "images", "news", "maps", "places", "videos"}:
        raise ValueError("Choose a supported Google Search type.")
    if type(number) is not int or not 1 <= number <= 100:
        raise ValueError("Choose between 1 and 100 results.")
    if type(page) is not int or not 1 <= page <= 100:
        raise ValueError("Choose a page between 1 and 100.")

    with AceDataCloud(
        api_token=token, base_url="https://api.acedata.cloud", max_retries=0
    ) as client:
        return client.search.google(
            query=query,
            type=search_type,
            number=number,
            page=page,
            country=(country or "").strip() or None,
            language=(language or "").strip() or None,
        )
