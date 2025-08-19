import unidecode

def extract_keywords(title):
    title = unidecode.unidecode(title).lower()
    words = title.split()
    stopwords = ['huong', 'dan', 'su', 'dung']
    keywords = [word for word in words if word not in stopwords]
    return set(keywords)

title_keywords_map = {
    title: extract_keywords(title) for title in instructs
}

# Create a dictionary of title to URL
title_url_map = dict(zip(instructs, instruct_urls))

# Function to match one product to a title and return URL
def match_product_title(product: str) -> str:
    normalized_product = unidecode.unidecode(product).lower()
    for title, keywords in title_keywords_map.items():
        if all(keyword in normalized_product for keyword in keywords):
            return title_url_map.get(title, "URL not found")
    return "No matching title"