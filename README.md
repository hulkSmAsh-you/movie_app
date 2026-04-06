# 🎬 MovieRecommender

A sophisticated movie recommendation engine built with Flask that combines collaborative filtering and content-based recommendations. Users can search for movies, rate them, write reviews, and receive personalized recommendations based on their taste.

## Features

✨ **Core Features:**
- 🔐 User authentication (registration, login, session management)
- 🎬 Search movies from TMDB database
- ⭐ Rate and review movies
- 💬 Read community reviews
- 📊 Personalized movie recommendations
- 🎭 Browse movies by genre
- 👤 User profile with statistics

✨ **Recommendation Engine:**
- Collaborative filtering (based on similar users)
- Content-based filtering (based on genres)
- Hybrid approach for better accuracy
- Smart scoring system

## Tech Stack

- **Backend:** Flask, SQLAlchemy
- **Database:** SQLite
- **Authentication:** Flask-Login
- **External API:** TMDB (The Movie Database)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Containerization:** Docker & Docker Compose

## Requirements

- Python 3.8+
- pip or conda
- TMDB API Key (free from [https://www.themoviedb.org/settings/api](https://www.themoviedb.org/settings/api))

## Installation

### 1. Clone/Setup the Project

```bash
cd movie_app/movie_app
```

### 2. Create Virtual Environment

```bash
# Using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Or using conda
conda create -n movieapp python=3.10
conda activate movieapp
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your TMDB API key
# Get free API key from: https://www.themoviedb.org/settings/api
nano .env  # or use your preferred editor
```

Edit `.env` and update:
```
TMDB_API_KEY=your_actual_tmdb_api_key_here
SECRET_KEY=your-secret-key-for-production
```

### 5. Initialize Database

```bash
# The database will be created automatically on first run
# Or you can pre-create it with:
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database created!')"
```

## Running the App

### Local Development

```bash
# Make sure virtual environment is activated
python app.py
```

Then open your browser and go to: `http://localhost:5000`

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or just run in background
docker-compose up -d
```

Access the app at: `http://localhost:5000`

## Usage Guide

### 1. **User Registration**
- Click "Sign Up" on the home page
- Enter username, email, and password
- Account is created instantly

### 2. **Search Movies**
- Use the search bar in the navigation
- Browse results and click on a movie

### 3. **Rate & Review**
- On any movie detail page, scroll down
- Click "Rate" to give a 1-10 rating
- Write a review with title and content

### 4. **Get Recommendations**
- Once you rate a few movies, go to "For You" section
- Recommendations appear based on your ratings
- Keep rating more movies to improve recommendations

### 5. **Browse by Genre**
- Click "Genres" in navigation
- Select a genre to see all movies in that category

### 6. **View Profile**
- Click your username to see your statistics
- View all movies you've rated
- See your average rating and other stats

## Project Structure

```
movie_app/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models (User, Movie, Rating, Review)
├── tmdb_api.py            # TMDB API client
├── recommendations.py     # Recommendation engine logic
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose configuration
├── .env.example          # Environment variables template
├── static/
│   └── style.css         # CSS styling
├── templates/
│   ├── base.html         # Base template
│   ├── index.html        # Home page
│   ├── register.html     # Registration page
│   ├── login.html        # Login page
│   ├── search.html       # Search results
│   ├── movie_details.html # Movie detail page
│   ├── profile.html      # User profile
│   ├── genres.html       # Genre browse
│   ├── genre_movies.html # Genre movies list
│   ├── recommendations.html # Recommendations page
│   ├── 404.html          # 404 error page
│   └── 500.html          # 500 error page
└── database.db           # SQLite database (auto-created)
```

## Database Schema

### User
- id, username, email, password_hash, created_at

### Movie
- id, tmdb_id, title, overview, poster_path, release_date, vote_average, genres

### Rating
- id, user_id, movie_id, score (1-10), created_at, updated_at

### Review
- id, user_id, movie_id, title, content, created_at, updated_at

## Recommendation Algorithm

The engine uses a hybrid approach:

1. **Collaborative Filtering**: 
   - Finds users with similar movie tastes
   - Recommends movies rated highly by similar users
   - Scores: User rating score (1-10)

2. **Content-Based Filtering**:
   - Finds genres the user likes (from high ratings)
   - Recommends movies in those genres
   - Scores: Movie popularity + genre overlap

3. **Hybrid Scoring**:
   - Combines both approaches
   - Deduplicates recommendations
   - Returns top 50 ranked by total score

## API Endpoints

### Authentication
- `GET/POST /register` - User registration
- `GET/POST /login` - User login
- `GET /logout` - User logout

### Movies
- `GET /` - Home page (recommendations or popular movies)
- `GET /search` - Search movies
- `GET /movie/<tmdb_id>` - Movie details
- `POST /movie/<tmdb_id>/add-to-collection` - Add movie to collection

### Ratings & Reviews
- `POST /movie/<id>/rate` - Rate a movie
- `POST /movie/<id>/review` - Write/update review
- `DELETE /movie/<id>/rating` - Delete rating
- `DELETE /movie/<id>/review` - Delete review

### User
- `GET /profile` - User profile
- `GET /recommendations` - Get recommendations

### Genres
- `GET /genres` - Browse genres
- `GET /genre/<id>` - Movies in genre

## Configuration

Edit `config.py` to customize:
- Database URI
- TMDB API settings
- Pagination
- Session settings

## Troubleshooting

### TMDB API Key Not Working
- Verify API key is correct in `.env`
- Check API key is enabled in TMDB account settings
- Ensure you have network connectivity

### Database Errors
- Delete `movie_app.db` to reset database
- Run `python -c "from app import app, db; app.app_context().push(); db.create_all()"`

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`
- Or kill process: `lsof -ti:5000 | xargs kill -9`

### Docker Issues
- Ensure Docker daemon is running
- Remove old containers: `docker-compose down`
- Rebuild: `docker-compose up --build`

## Performance Tips

1. **Add database indexes**: Already set on tmdb_id, user_id, movie_id
2. **Cache recommendations**: Can be added in recommendations.py
3. **Limit recommendation calculations**: Currently limited to 50 results
4. **Pagination**: Results are paginated (12 per page for movies)

## Future Enhancements

- [ ] User follows/friends system
- [ ] Social sharing of reviews
- [ ] Advanced filtering and sorting
- [ ] Email notifications
- [ ] API endpoints for mobile app
- [ ] Caching layer (Redis)
- [ ] More sophisticated ML-based recommendations
- [ ] Export ratings to CSV
- [ ] Dark mode toggle
- [ ] Watchlist functionality

## License

This project is open source and available under the MIT License.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review TMDB API documentation
3. Check Flask-SQLAlchemy docs
4. Open an issue in the repository

## Credits

- Movie data from [TMDB (The Movie Database)](https://www.themoviedb.org/)
- Built with [Flask](https://flask.palletsprojects.com/)
- Icons from emoji 🎬
