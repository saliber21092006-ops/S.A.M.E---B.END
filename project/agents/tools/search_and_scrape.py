from django.conf import settings
import requests, tavily

tav_api_key = settings.TAVILY_API_KEY
client = tavily.TavilyClient(api_key=tav_api_key)

def search_web(query: str, max_results: int = 5):
    """
    Search the web for up-to-date information.
    Use this when the user asks about current events, news,
    prices, or anything you don't know.
    """

    try:
        response = client.search(
            query=query,
            search_depth='advanced',
            topic='general',
            max_results=max_results,
            include_answer=True,
            include_raw_content=False
        )

        output = f"Answers: {response.get('answer', 'No direct answer')} \n\n Sources:\n"
        for res in response.get('results', []):
            output += f"- {res['title']} \n - {res['url']} \n - {res['content'][:1000]}"
        return output

    except Exception as e:
        raise TimeoutError(f'search failed {e}')
    

def scrape_url(url: str):
    """
    Scrape the full content of a specific URL.
    Use this after search_web gives you a useful link and
    you need the full article/page details.
    """
    try:
        response = client.extract(url, extract_depth='advanced')
        results = response.get('results', [])

        if not results:
            raise ValueError(f'Couldn\'t extract contents from the url {url}')
        return results[0].get('raw_content', '')
    except Exception as e:
        raise ValueError(f"Error scraping the url: {url}")