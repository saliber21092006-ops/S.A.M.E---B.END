"""Registers all tools"""
from .registry import ToolRegistry
from .tools import document_tools, basic_math, fun_tools, search_and_scrape


REGISTRAR = ToolRegistry()

REGISTRAR.register(
    name="add_numbers",
    description="Adds two numbers",
    parameters={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["a", "b"],
        "additionalProperties": False
    },
    function=basic_math.add_numbers
)

REGISTRAR.register(
    name="multiply_numbers",
    description="Multiplies two numbers",
    parameters={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["a", "b"],
        "additionalProperties": False
    },
    function=basic_math.multiply_numbers
)

REGISTRAR.register(
    name="divide_numbers",
    description="Divides two numbers",
    parameters={
        "type": "object",
        "properties": {
            "a": {"type": "number"},
            "b": {"type": "number"}
        },
        "required": ["a", "b"],
        "additionalProperties": False
    },
    function=basic_math.divide_numbers
)

# REGISTRAR.register(
#     name="search_and_scrape",
#     description="Searches the web for a query, scrapes the top results, and returns formatted context",
#     parameters={
#         "type": "object",
#         "properties": {
#             "query": {"type": "string"},
#             "num_results": {"type": "number"}
#         },
#         "required": ["query", "num_results"],
#         "additionalProperties": False
#     },
#     function=web_scraper.search_and_scrape
# )

# REGISTRAR.register(
#     name="scrape_url",
#     description="Fetches a webpage and extracts clean, readable text.",
#     parameters={
#         "type": "object",
#         "properties": {
#             "url": {"type": "string"},
#         },
#         "required": ["url"],
#         "additionalProperties": False
#     },
#     function=web_scraper.scrape_url
# )

REGISTRAR.register(
    name="launch_application",
    description="Search the web for up-to-date information. Use this when the user asks about current events, news, prices, or anything you don't know.",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "max_results": {"type": "number"}
        },
        "required": ["query", "max_results"],
        "additionalProperties": False
    },
    function=fun_tools.launch_application
)

REGISTRAR.register(
    name="create_file",
    description="Creates and saves a docx file",
    parameters={
        "type": "object",
        "properties": {
            "filename": {"type": "string"},
            "content": {"type": "string"}
        },
        "required": ["filename", "content"],
        "additionalProperties": False
    },
    function=fun_tools.create_file
)

REGISTRAR.register(
    name="search_web",
    description="Search the web for up-to-date information. Use this when the user asks about current events, news, prices, or anything you don't know.",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string"}
        },
        "required": ["query"],
        "additionalProperties": False
    },
    function=search_and_scrape.search_web
)

REGISTRAR.register(
    name="scrape_url",
    description="Scrape the full content of a specific URL. Use this after search_web gives you a useful link and you need the full article/page details.",
    parameters={
        "type": "object",
        "properties": {
            "url": {"type": "string"}
        },
        "required": ["url"],
        "additionalProperties": False
    },
    function=search_and_scrape.scrape_url
)

REGISTRAR.register(
    name="read_document",
    description="Reads and extracts text from .pdf, .docx, .csv, .xlsx, .json, .py, .md, or .txt files. Note: Legacy binary .doc files should be converted to .docx first.",
    parameters={
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
        },
        "required": ["file_path"],
        "additionalProperties": False
    },
    function=document_tools.read_document
)

REGISTRAR.register(
    name="analyze_document",
    description="Inspects a file and returns structural metadata, statistics, column summaries, or code/text metrics to help the agent analyze the file.",
    parameters={
        "type": "object",
        "properties": {
            "file_path": {"type": "string"},
        },
        "required": ["file_path"],
        "additionalProperties": False
    },
    function=document_tools.analyze_document
)

REGISTRAR.register(
    name="create_document",
    description="""
        Creates a downloadable file (.pdf, .docx, .xlsx, .csv, .txt, .py, .md) in the export folder.
        - For .pdf, .docx, .txt, .py, .md: pass 'content' as a string.
        - For .csv or .xlsx: pass 'content' as a list of dictionaries (JSON rows) or CSV string.
        Returns a JSON payload with the file path and download URL for the frontend.
    """,
    parameters={
        "type": "object",
        "properties": {
            "filename": {"type": "string"},
            "file_format": {"type": "string"},
            "content": {"type": "string" or "list[dict[str, Any]"},
            "title": {"type": "string"}
        },
        "required": ["filename", "file_format", "content", "title"],
        "additionalProperties": False
    },
    function=document_tools.create_document
)
