def build_media_queries(article, analysis):
    """
    Build multiple media search queries ranked
    from best to worst.
    """

    entities = analysis["entities"]

    story_type = (
        analysis["article"]["story_type"]
        .lower()
        .strip()
    )

    companies = entities.get("companies", [])
    people = entities.get("people", [])
    products = entities.get("products", [])
    organizations = entities.get("organizations", [])
    places = entities.get("places", [])

    source = article["source"].lower()

    # Remove the news publisher
    companies = [
        company
        for company in companies
        if company.lower() != source
    ]

    queries = []

    # Movies / TV
    if story_type in {
        "movie",
        "film",
        "television",
        "tv",
        "entertainment",
    }:
        if companies and products:
            queries.append(
                f"{companies[0]} {products[0]}"
            )

    # Sports
    if story_type == "sports":
        if organizations:
            queries.extend(organizations)

    # Technology
    if len(companies) >= 2:
        queries.append(
            f"{companies[0]} {companies[1]}"
        )

    queries.extend(companies)
    queries.extend(products)
    queries.extend(organizations)
    queries.extend(people)
    queries.extend(places)

    queries.append(article["title"])

    # Remove duplicates
    seen = set()
    cleaned = []

    for query in queries:

        query = str(query).strip()

        if not query:
            continue

        key = query.lower()

        if key in seen:
            continue

        seen.add(key)
        cleaned.append(query)

    return cleaned


def build_media_query(article, analysis):
    """
    Backwards compatibility for providers
    expecting a single query.
    """

    queries = build_media_queries(
        article,
        analysis,
    )

    if queries:
        return queries[0]

    return article["title"]