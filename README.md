# NEXT Bay AI Shopping Assistant

I built this project to explore how AI can improve the way gamers find and compare products on a gaming marketplace.

Instead of searching through listings manually, users can describe what they're looking for, set a budget, compare available options, and ask follow-up questions in a conversation.

The assistant uses Google Gemini to understand requests and Python tools to retrieve information from the product catalogue.

## Live Demo

https://nextbay-ai-shopping-assistant.streamlit.app/

## Features

- **Natural Language Search:** Find gaming products by describing what you're looking for.
- **Budget Filtering:** Find listings within a specified USDT budget.
- **Price Comparison:** Compare available products and their prices.
- **AI Recommendations:** Get suggestions based on available listing information.
- **Conversational Shopping:** Ask follow-up questions without restarting your search.
- **Grounded Responses:** Product information is retrieved from the catalogue rather than invented by the AI.
- **Unavailable Product Detection:** Get informed when a requested product isn't found.

## Technology Stack

- Python
- Google Gemini API
- Google GenAI SDK
- Streamlit
- Pandas
- CSV
- GitHub
- Streamlit Community Cloud

## How It Works

1. The user submits a shopping request.
2. Gemini interprets the request.
3. Gemini calls Python tools to search, compare, or recommend products.
4. The tools retrieve matching listings from the product catalogue.
5. Gemini presents the results in a conversational format.
6. Users can ask follow-up questions about the results.

## Project Structure

```text
nextbay-ai-shopping-assistant/
│
├── app.py
├── nextbay_product_listings.csv
├── requirements.txt
└── README.md
