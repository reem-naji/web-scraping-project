import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt
from scraper import scrape, clean_data

st.set_page_config(page_title="Books Dashboard", page_icon="📚", layout="wide")
st.title("📚 Books to Scrape — Analysis Dashboard")

# ── 1. Scraping ──────────────────────────────────────────────────────────────

st.header("1. Select Categories to Scrape")

# Categories are ordered to match the site's URL index scheme (index starts at 2).
AVAILABLE_CATEGORIES = [
    "Travel", "Mystery", "Historical Fiction", "Sequential Art", "Classics",
    "Philosophy", "Romance", "Womens Fiction", "Fiction", "Childrens",
    "Religion", "Nonfiction", "Music", "Default", "Science Fiction",
    "Sports and Games", "Add a comment", "Fantasy", "New Adult", "Young Adult",
    "Science", "Poetry", "Paranormal", "Art", "Psychology", "Autobiography",
    "Parenting", "Adult Fiction", "Humor", "Horror", "History", "Food and Drink",
    "Christian Fiction", "Business", "Biography", "Thriller", "Contemporary",
    "Spirituality", "Academic", "Self Help", "Historical", "Christian",
    "Suspense", "Short Stories", "Novels", "Health", "Politics", "Cultural",
    "Erotica", "Crime",
]

selected_categories = st.multiselect("Choose book categories:", AVAILABLE_CATEGORIES)

if st.button("Scrape Books"):
    if not selected_categories:
        st.warning("Please select at least one category.")
    else:
        with st.spinner(f"Scraping {len(selected_categories)} category/categories…"):
            raw = scrape(selected_categories)
            scraped_df = clean_data(pd.DataFrame(raw))
            if not scraped_df.empty:
                st.session_state.df = scraped_df
                st.success(f"Scraped {len(scraped_df)} books successfully!")
            else:
                st.error("No books found. Try different categories.")

# ── 2. Data overview ─────────────────────────────────────────────────────────

st.header("2. Data Overview")

if "df" not in st.session_state or st.session_state.df is None:
    st.info("Select one or more categories above and click **Scrape Books** to get started.")
    st.stop()

df = st.session_state.df

st.dataframe(df[["title", "price", "rating", "category"]], use_container_width=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total books", len(df))
with col2:
    st.metric("Categories", df["category"].nunique())
with col3:
    st.metric("Avg. rating", f"{df['rating'].mean():.1f} ⭐")
with col4:
    st.metric("Avg. price", f"£{df['price'].mean():.2f}")

# ── 3. Visualisations ────────────────────────────────────────────────────────

st.header("3. Visualisations")

# --- Chart 1: Top-5 categories across star ratings (stacked bar) -------------
st.subheader("Top 5 Categories by Star Rating")

top_categories = df["category"].value_counts().nlargest(5).index
rating_category_counts = pd.crosstab(df["rating"], df["category"])
chart_data = (
    rating_category_counts[top_categories]
    .reset_index()
    .melt(id_vars="rating", var_name="category", value_name="count")
)

chart1 = (
    alt.Chart(chart_data)
    .mark_bar()
    .encode(
        x=alt.X("rating:O", title="Star Rating"),
        y=alt.Y("sum(count):Q", title="Number of Books"),
        color=alt.Color("category:N", legend=alt.Legend(title="Top 5 Categories")),
        order=alt.Order("category:O", sort="ascending"),
        tooltip=["category", "rating", "count"],
    )
    .properties(width=800, height=400)
    .configure_axis(labelFontSize=12, titleFontSize=13)
    .configure_legend(orient="right", titleFontSize=13, labelFontSize=12)
)

st.altair_chart(chart1, use_container_width=True)

# --- Chart 2: Rating distribution --------------------------------------------
st.subheader("Distribution of Book Ratings")

rating_counts = df["rating"].value_counts().reset_index(name="count")
chart2 = (
    alt.Chart(rating_counts)
    .mark_bar()
    .encode(
        x=alt.X("rating:O", title="Star Rating"),
        y=alt.Y("count:Q", title="Number of Books"),
        color=alt.Color("rating:O", scale=alt.Scale(scheme="magma")),
        tooltip=["rating", "count"],
    )
    .properties(width=600, height=350)
)

st.altair_chart(chart2, use_container_width=True)

# --- Chart 3: Average price per category -------------------------------------
st.subheader("Average Price per Category (£)")

avg_price = df.groupby("category")["price"].mean().sort_values()
st.bar_chart(avg_price, x_label="Average Price (£)", y_label="Category")

# --- Chart 4: Price distribution (histogram + KDE) ---------------------------
st.subheader("Distribution of Book Prices")

fig, ax = plt.subplots(figsize=(10, 5))
sns.histplot(df["price"], bins=20, kde=True, color="steelblue", ax=ax)
ax.set_xlabel("Price (£)")
ax.set_ylabel("Number of Books")
ax.set_title("Distribution of Book Prices")
plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

# --- Chart 5: Number of books per category -----------------------------------
st.subheader("Number of Books per Category")

category_counts = df.groupby("category").size().sort_values()
fig2, ax2 = plt.subplots(figsize=(10, max(4, len(category_counts) * 0.4)))
sns.barplot(x=category_counts.values, y=category_counts.index, palette="viridis", ax=ax2)
ax2.set_xlabel("Number of Books")
ax2.set_ylabel("Category")
ax2.set_title("Number of Books per Category")
plt.tight_layout()
st.pyplot(fig2)
plt.close(fig2)
