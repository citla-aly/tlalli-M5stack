import os
import requests
import streamlit as st
from dotenv import load_dotenv
import pycountry

load_dotenv() # Reads the key value from .env and adds them to environment variable.

tmdb_api_key = os.getenv("tmdb_api_key", "")
backend_url = os.getenv("backend_url", "http://127.0.0.1:8080")

st.set_page_config(page_title="JustCATch", page_icon="🐱", layout="wide")

#Small CSS to style the movie cards and the page layout. It adds a hover effect to the movie cards and some padding to the container.
st.markdown("""
<style>
.movie-card {
    padding: 0.75rem;
    border-radius: 16px;
    border: 1px solid rgba(250, 250, 250, 0.10);
    background: rgba(255,255,255,0.04);
    transition: transform 0.20s ease, box-shadow 0.20s ease, border-color 0.20s ease, background 0.20s ease;
    margin-bottom: 1rem;
}
.movie-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 12px 28px rgba(0,0,0,0.35);
    border-color: rgba(255,255,255,0.22);
    background: rgba(255,255,255,0.07);
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
</style>
""", unsafe_allow_html=True)

#Session state to keep results and selected movie between reruns.
if "results" not in st.session_state:
    st.session_state.results = None

if "selected_movies" not in st.session_state:
    st.session_state.selected_movies = []

if "selected_movie_ids" not in st.session_state:
    st.session_state.selected_movie_ids = []

if "selected_movie_id" not in st.session_state:
    st.session_state.selected_movie_id = None

if "similar_users" not in st.session_state:
    st.session_state.similar_users = []

if "search_title" not in st.session_state:
    st.session_state.search_title = ""

if "selected_labels" not in st.session_state:
    st.session_state.selected_labels = []

if "clear_preferences" not in st.session_state:
    st.session_state.clear_preferences = False

if "movies_to_remove" not in st.session_state:
    st.session_state.movies_to_remove = []

st.title("JustCATch 🐱")
st.caption("Discover movies, ratings, posters, and recommendations here!")
st.markdown("""
> "To see the world, things dangerous to come to, to see behind walls, draw closer,  
> to find each other, and to feel. That is the purpose of life..."  
> — *The Secret Life of Walter Mitty*
""")
st.markdown("""
### How it works
1. **Search and add movies you like** using the search bar on the left.  
2. Click **Recommend** to get personalized suggestions based on users with similar preferences.  
3. Click **Show global recommendations** if you want to explore popular movies based on general trends.  
4. Click **View details below** on any recommended movie to see its poster, overview, and trailer.  
5. Enjoy discovering your next favorite movie!
            """)

#Functions: 
def get_language_name(code): #This function takes a language code (ISO 639 like 'en' for English) and returns the full language name.
    if not code:
        return "Unknown"

    try: #pycountry is a library that provides information about countries, languages, etc. 
        language = pycountry.languages.get(alpha_2=code.lower()) #Get the object language that matches given the code. Alpha_2 is a feature from language.
        if language and hasattr(language, "name"): #If language is not None and has the attribute name. 
            return language.name
    except Exception:
        pass
    
    return code

@st.cache_data(show_spinner=False) #save results of this function in cache to avoid reloading every time.
def get_title_suggestions(prefix, limit=15):
    if not prefix:
        return []

    try:
        response = requests.get(
            f"{backend_url}/titles",
            params={"prefix": prefix, "limit": limit},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("results", [])
    except Exception as e:
        st.warning(f"Could not load suggestions: {e}")

    return []

@st.cache_data(show_spinner=False, ttl=300)
def get_global_recommendations(limit=10):
    response = requests.get(
        f"{backend_url}/recommendations/global",
        params={"limit": limit},
        timeout=30
    )
    response.raise_for_status()
    return response.json()

def get_personalized_recommendations(movie_ids, top_k=5, limit=10):
    response = requests.post(
        f"{backend_url}/recommendations",
        json={
            "movie_ids": movie_ids,
            "top_k": top_k,
            "limit": limit
        },
        timeout=60
    )
    response.raise_for_status()
    return response.json()

@st.cache_data(show_spinner=False, ttl=300)
def get_movie_details(movie_id):
    response = requests.get(
        f"{backend_url}/movie/{int(movie_id)}",
        timeout=30
    )
    response.raise_for_status()
    return response.json()

#get tmbd data like json.
@st.cache_data(show_spinner=False, ttl=86400)
def get_tmdb_data(tmdb_id):
    if not tmdb_api_key or not tmdb_id:
        return None
 #request http to tmdb api with url, params and timeout of 10 seconds. If the status code is 200 (OK), return the json data of the response. If there is an exception, show a warning with the error message. If there is no api key or tmdb id, return None.
    url = f"https://api.themoviedb.org/3/movie/{int(tmdb_id)}"
    params = { "api_key": tmdb_api_key,"language": "en-US"}
    try:
        response = requests.get(url, params=params, timeout=10)     
        if response.status_code == 200: # status code http 200 ok, 404 not found, etc.
            return response.json()
    except Exception as e:
        st.warning(f"TMDB error: {e}")

    return None

@st.cache_data(show_spinner=False, ttl=86400)
def get_tmdb_trailer(tmdb_id): #Function to get the trailer url from tmdb. It makes a request to the tmdb api to get the videos of the movie and returns the url of the first trailer found. If there is no trailer, it returns None. If there is an exception, it shows a warning with the error message.
    if not tmdb_api_key or not tmdb_id:
        return None

    url = f"https://api.themoviedb.org/3/movie/{int(tmdb_id)}/videos"
    params = {"api_key": tmdb_api_key, "language": "en-US"}

    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])

            for video in results:
                if video.get("site") == "YouTube" and video.get("type") == "Trailer":
                    return f"https://www.youtube.com/watch?v={video.get('key')}"

            for video in results:
                if video.get("site") == "YouTube":
                    return f"https://www.youtube.com/watch?v={video.get('key')}"
    except Exception as e:
        st.warning(f"TMDB trailer error: {e}")

    return None

#Function to render results and selected movie details.
def render_results(results):
    if not results:
        st.info("No movies found.")
        return

    st.subheader("Recommended movies")

    #Display in grid 
    num_cols = 3
    rows = [results[i:i + num_cols] for i in range(0, len(results), num_cols)]

    for row in rows:
        cols = st.columns(num_cols)

        for col, movie in zip(cols, row):
            with col:
                st.markdown('<div class="movie-card">', unsafe_allow_html=True)

                tmdb_data = get_tmdb_data(movie.get("tmdbId"))

                #Poster
                if tmdb_data and tmdb_data.get("poster_path"):
                    poster_url = f"https://image.tmdb.org/t/p/w500{tmdb_data['poster_path']}"
                    st.image(poster_url, use_container_width=True)
                else:
                    st.write("No image")

                #Title
                st.markdown(f"**{movie['title']}**")

                #Genres
                st.caption(movie.get("genres", ""))

                #See details button. 
                if st.button("View details below", key=f"btn_{movie['movieId']}"):
                    st.session_state.selected_movie_id = movie["movieId"]

                st.markdown("</div>", unsafe_allow_html=True)

    #Movie details when user clicks "View details"
    if st.session_state.selected_movie_id:
        st.markdown("---")
        st.subheader("Movie details")

        selected_movie_id = st.session_state.selected_movie_id
        details_response = get_movie_details(selected_movie_id)
        movie = details_response.get("movie", {})

        if movie:
            tmdb_data = get_tmdb_data(movie.get("tmdbId"))
            trailer_url = get_tmdb_trailer(movie.get("tmdbId"))

            col1, col2 = st.columns([1, 2])

            with col1: #Show poster left-side. 
                if tmdb_data and tmdb_data.get("poster_path"):
                    poster_url = f"https://image.tmdb.org/t/p/w500{tmdb_data['poster_path']}"
                    st.image(poster_url, use_container_width=True)
                else:
                    st.write("No poster available.")

            with col2: #Show details right-side.
                st.markdown(f"## {movie.get('title', 'Unknown title')}")
                st.write(f"**Movie ID:** {movie.get('movieId', '')}")
                st.write(f"**Genres:** {movie.get('genres', '')}")

                metric1, metric2, metric3 = st.columns(3)
                metric1.metric("Average rating", movie.get("avg_rating", "N/A")) #TODO : change for release year ?
                metric2.metric("Rating count", movie.get("rating_count", "N/A"))
                metric3.metric("TMDB ID", movie.get("tmdbId", "N/A"))

                st.write(f"**IMDb ID:** {movie.get('imdbId', '')}")

                if tmdb_data and tmdb_data.get("overview"):
                    st.write("### Overview")
                    st.write(tmdb_data["overview"])

                if trailer_url:
                    st.write("### Trailer")
                    st.video(trailer_url)

#UI's logic:

with st.sidebar:
    st.header("Recommendation options")
        
    title = st.text_input("Search titles. Enter to autocomplete", key="search_title") #title 
    suggestions = get_title_suggestions(title, limit=15)

    #Apply pending clear/remove actions before creating selection widgets.
    if st.session_state.clear_preferences:
        st.session_state.selected_movies = []
        st.session_state.selected_movie_ids = []
        st.session_state.selected_labels = []
        st.session_state.clear_preferences = False

    if st.session_state.movies_to_remove:
        remaining_labels = []
        remaining_ids = []

        for label, movie_id in zip(st.session_state.selected_movies, st.session_state.selected_movie_ids):
            if label not in st.session_state.movies_to_remove:
                remaining_labels.append(label)
                remaining_ids.append(movie_id)

        st.session_state.selected_movies = remaining_labels
        st.session_state.selected_movie_ids = remaining_ids
        st.session_state.selected_labels = remaining_labels
        st.session_state.movies_to_remove = []

    movie_id_to_label = {}
    label_to_movie_id = {}

    for movie_id, label in zip(st.session_state.selected_movie_ids, st.session_state.selected_movies):
        movie_id_to_label[movie_id] = label
        label_to_movie_id[label] = movie_id

    #Keep selected labels synchronized with selected movie ids.
    synced_labels = []
    for movie_id in st.session_state.selected_movie_ids:
        if movie_id in movie_id_to_label:
            synced_labels.append(movie_id_to_label[movie_id])

    st.session_state.selected_labels = synced_labels

    #Show clickable suggestions under the search box.
    if title and suggestions:
        st.caption("Click to add:")
        for suggestion in suggestions[:8]:
            button_key = f"suggestion_{suggestion['movieId']}"
            if st.button(suggestion["title"], key=button_key, use_container_width=True):
                if suggestion["movieId"] not in st.session_state.selected_movie_ids:
                    st.session_state.selected_movie_ids.append(suggestion["movieId"])
                    st.session_state.selected_movies.append(suggestion["title"])
                    st.session_state.selected_labels.append(suggestion["title"])

                st.rerun()
    limit = st.slider("Number of recommendations", 1, 10, 3, 1)

    recommend_btn = st.button("Recommend")
    global_btn = st.button("Show global recommendations")

#Show selected movies with remove buttons.
if st.session_state.selected_movies:
    col1, col2 = st.columns([8, 1])
    with col1:
        st.markdown("### Your preferences")
    
    with col2:
        if st.button("Clear", type="secondary"):
            st.session_state.clear_preferences = True
            st.rerun()

    movies_to_remove = []

    for movie in st.session_state.selected_movies:
        col1, col2 = st.columns([8, 1])

        with col1:
            st.write(f"🎬 {movie}")

        with col2:
            if st.button("Remove", key=f"remove_{movie}"):
                movies_to_remove.append(movie)

    if movies_to_remove:
        st.session_state.movies_to_remove = movies_to_remove
        st.rerun()

#Main area to show results and details.:
if recommend_btn:
    try:
        if not st.session_state.selected_movie_ids:
            st.warning("Please select at least one movie.")
        else:
            response = get_personalized_recommendations(
                movie_ids=st.session_state.selected_movie_ids,
                top_k=5,
                limit=limit
            )
            st.session_state.results = response.get("results", [])
            st.session_state.similar_users = response.get("similar_users", [])
            st.session_state.selected_movie_id = None
    except Exception as e:
        st.error(f"An error occurred: {e}")

if global_btn:
    try:
        response = get_global_recommendations(limit=limit)
        st.session_state.results = response.get("results", [])
        st.session_state.similar_users = []
        st.session_state.selected_movie_id = None
    except Exception as e:
        st.error(f"An error occurred: {e}")

if st.session_state.results is not None:
    try:
        render_results(st.session_state.results)
    except Exception as e:
        st.error(f"An error occurred: {e}")