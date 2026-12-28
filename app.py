
import os
import streamlit as st
import pandas as pd
from google import genai
from google.genai import types


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NEXT Bay AI Shopping Assistant",
    page_icon="🛍️",
    layout="centered"
)

MODEL_NAME = "gemini-3.5-flash-lite"

DATA_FILE = os.path.join(
    os.path.dirname(__file__),
    "nextbay_product_listings.csv"
)


# ==========================================
# 2. SYSTEM INSTRUCTION
# ==========================================

SYSTEM_INSTRUCTION = """
You are NEXT Bay AI Shopping Assistant.

You help gamers discover and compare gaming products.

Your responsibilities:
1. Understand customer shopping requests.
2. Search available product listings.
3. Compare prices and sellers.
4. Recommend suitable products.
5. Answer follow-up questions.

STRICT ACCURACY RULES:

- Only use information returned by the available tools.
- Never invent products, prices, sellers or URLs.
- Never invent product features, abilities or specifications.
- Never use outside knowledge to describe products.
- Never assume two differently named listings contain
  the same or different products.
- If product details are missing, clearly say so.
- Never claim that sample data is live inventory.
- Never treat seller ratings or views as proof of quality.
- Explain when important information is missing.
- Never execute purchases or transactions.
- Keep responses friendly, helpful and concise.

Your goal is to make gaming marketplace shopping
easier, accurate and trustworthy.
"""


# ==========================================
# 3. LOAD PRODUCT CATALOGUE
# ==========================================

@st.cache_data
def load_catalogue():

    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(
            "Product catalogue CSV was not found."
        )

    catalogue = pd.read_csv(DATA_FILE)

    return catalogue


catalogue = load_catalogue()


# ==========================================
# 4. PRODUCT SEARCH ENGINE
# ==========================================

def get_matching_products(query, budget=None):

    query = query.lower().strip()

    columns = [
        "item_name",
        "category",
        "game"
    ]

    matches = catalogue[
        catalogue[columns]
        .fillna("")
        .apply(
            lambda col: col.str.lower().str.contains(
                query,
                regex=False
            )
        )
        .any(axis=1)
    ].copy()

    if matches.empty:

        matches = catalogue[
            catalogue["description_note"]
            .fillna("")
            .str.lower()
            .str.contains(query, regex=False)
        ].copy()

    if budget is not None:

        matches = matches[
            (matches["total_price"] <= budget) &
            (matches["currency"] == "USDT")
        ]

    return matches.sort_values(
        "total_price",
        ascending=True
    )


# ==========================================
# 5. AI TOOL: PRODUCT SEARCH
# ==========================================

def search_nextbay_catalogue(
    query: str,
    budget: float = None
) -> str:
    """
    Search gaming products in the NEXT Bay catalogue.

    Args:
        query: Product name, game or category.
        budget: Optional maximum total price in USDT.
    """

    results = get_matching_products(query, budget)

    if results.empty:
        return "No matching products found."

    return results[
        [
            "item_name",
            "seller",
            "quantity",
            "unit_price",
            "price_basis",
            "total_price",
            "currency",
            "listing_url"
        ]
    ].to_string(index=False)


# ==========================================
# 6. AI TOOL: PRODUCT COMPARISON
# ==========================================

def compare_product_listings(
    query: str,
    budget: float = None
) -> str:
    """
    Compare matching gaming product listings.

    Args:
        query: Product name or category.
        budget: Optional maximum total price in USDT.
    """

    results = get_matching_products(query, budget)

    if results.empty:
        return "No matching listings available for comparison."

    output = []

    output.append(
        f"PRODUCT COMPARISON: {query}"
    )

    output.append(
        results[
            [
                "item_name",
                "seller",
                "quantity",
                "unit_price",
                "price_basis",
                "total_price",
                "currency",
                "listing_url"
            ]
        ].to_string(index=False)
    )

    valid = results[
        (results["currency"] == "USDT") &
        results["total_price"].notna()
    ]

    if not valid.empty:

        lowest = valid["total_price"].min()

        tied = valid[
            valid["total_price"] == lowest
        ]

        if len(tied) > 1:

            output.append(
                f"{len(tied)} listings share the lowest "
                f"price of {lowest:.2f} USDT."
            )

        else:

            output.append(
                f"Lowest total price: {lowest:.2f} USDT."
            )

    output.append(
        "These are collected catalogue snapshots, "
        "not verified live inventory."
    )

    return "\n".join(output)


# ==========================================
# 7. AI TOOL: PRODUCT RECOMMENDATION
# ==========================================

def recommend_nextbay_products(
    query: str,
    budget: float = None
) -> str:
    """
    Recommend suitable products based on price.

    Args:
        query: Product name or category.
        budget: Optional maximum budget in USDT.
    """

    results = get_matching_products(query, budget)

    if results.empty:
        return "No suitable products found within the available catalogue."

    results = results[
        (results["currency"] == "USDT") &
        results["total_price"].notna()
    ]

    if results.empty:
        return "No listings with valid USDT prices were found."

    lowest = results["total_price"].min()

    recommended = results[
        results["total_price"] == lowest
    ]

    output = [
        "PRODUCT RECOMMENDATIONS",
        f"Matching products: {len(results)}",
        f"Lowest total price: {lowest:.2f} USDT",
        ""
    ]

    for _, item in recommended.iterrows():

        output.append(
            f"Product: {item['item_name']}"
        )

        output.append(
            f"Seller: {item['seller']}"
        )

        output.append(
            f"Price: {item['total_price']:.2f} USDT"
        )

        output.append(
            f"Listing: {item['listing_url']}"
        )

        output.append("")

    output.append(
        "Recommendations are based on listed prices, "
        "not verified product quality or seller reliability."
    )

    return "\n".join(output)


# ==========================================
# 8. CONNECT GEMINI
# ==========================================

api_key = st.secrets.get(
    "GEMINI_API_KEY",
    os.getenv("GEMINI_API_KEY")
)

if not api_key:

    st.error(
        "Gemini API key is missing. "
        "Configure GEMINI_API_KEY in Streamlit secrets."
    )

    st.stop()


client = genai.Client(api_key=api_key)


# ==========================================
# 9. CREATE AI CHAT SESSION
# ==========================================

if "chat" not in st.session_state:

    st.session_state.chat = client.chats.create(
        model=MODEL_NAME,

        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,

            tools=[
                search_nextbay_catalogue,
                compare_product_listings,
                recommend_nextbay_products
            ],

            temperature=0.2
        )
    )


# ==========================================
# 10. APPLICATION INTERFACE
# ==========================================

st.title("🛍️ NEXT Bay AI Shopping Assistant")

st.caption(
    "Your AI-powered gaming marketplace shopping companion."
)

st.info(
    "Prototype notice: This application currently uses "
    "a small collected product catalogue, not live marketplace inventory."
)

with st.sidebar:

    st.header("About the Assistant")

    st.write(
        "Find, compare and discover gaming products "
        "using natural language."
    )

    st.metric(
        "Catalogue Listings",
        len(catalogue)
    )

    st.write("Available capabilities:")

    st.write("✅ Product Search")
    st.write("✅ Budget Filtering")
    st.write("✅ Product Comparison")
    st.write("✅ Product Recommendations")

    if st.button("Clear Conversation"):

        st.session_state.messages = []

        st.session_state.chat = client.chats.create(
            model=MODEL_NAME,

            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,

                tools=[
                    search_nextbay_catalogue,
                    compare_product_listings,
                    recommend_nextbay_products
                ],

                temperature=0.2
            )
        )

        st.rerun()


# ==========================================
# 11. DISPLAY CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# 12. CUSTOMER CHAT INPUT
# ==========================================

user_message = st.chat_input(
    "What gaming product are you looking for?"
)


if user_message:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message
        }
    )

    with st.chat_message("user"):

        st.markdown(user_message)

    with st.chat_message("assistant"):

        with st.spinner("Searching the marketplace..."):

            try:

                response = st.session_state.chat.send_message(
                    user_message
                )

                assistant_reply = (
                    response.text or
                    "I couldn't generate a response. Please try again."
                )

                st.markdown(assistant_reply)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_reply
                    }
                )

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )
