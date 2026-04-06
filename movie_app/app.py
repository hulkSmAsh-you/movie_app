from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Movie, Rating, Review
from recommendations import RecommendationEngine
import json
from functools import wraps
import os

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Home page - show recommendations or popular movies"""
    page = request.args.get('page', 1, type=int)
    
    if current_user.is_authenticated:
        # Get personalized recommendations
        recommendations = RecommendationEngine.get_recommendations_for_user(current_user.id, limit=20)
        user_stats = RecommendationEngine.get_user_stats(current_user.id)
        
        # Check if user has any ratings
        has_ratings = user_stats['total_movies'] > 0
        
        return render_template('index.html', 
                             recommendations=recommendations,
                             user_stats=user_stats,
                             has_ratings=has_ratings)
    else:
        # Show all movies added by users
        movies = Movie.query.order_by(Movie.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
        return render_template('index.html', 
                             movies=movies.items,
                             total_pages=movies.pages,
                             current_page=page)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return redirect(url_for('register'))
        
        if password != confirm:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'error')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        
        # Create user
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            flash('Invalid username or password.', 'error')
            return redirect(url_for('login'))
        
        login_user(user, remember=request.form.get('remember'))
        return redirect(url_for('index'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

@app.route('/add-movie', methods=['GET', 'POST'])
@login_required
def add_movie():
    """Add a new movie"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        genre = request.form.get('genre', '').strip()
        release_year = request.form.get('release_year', type=int)
        
        if not title or not description or not genre:
            flash('All fields are required.', 'error')
            return redirect(url_for('add_movie'))
        
        movie = Movie(
            user_id=current_user.id,
            title=title,
            description=description,
            genre=genre,
            release_year=release_year
        )
        db.session.add(movie)
        db.session.commit()
        
        flash('Movie added successfully!', 'success')
        return redirect(url_for('movie_details', movie_id=movie.id))
    
    return render_template('add_movie.html')

@app.route('/search')
def search():
    """Search movies"""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query:
        flash('Please enter a search query.', 'error')
        return redirect(url_for('index'))
    
    # Search in user-added movies
    movies = Movie.query.filter(
        Movie.title.contains(query) | Movie.description.contains(query) | Movie.genre.contains(query)
    ).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('search.html', 
                         movies=movies.items,
                         query=query,
                         current_page=page,
                         total_pages=movies.pages)

@app.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    """Movie details page"""
    movie = Movie.query.get_or_404(movie_id)
    
    # If user is logged in, get their rating and reviews
    user_rating = None
    user_review = None
    if current_user.is_authenticated:
        user_rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
        user_review = Review.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
    
    # Get all reviews for this movie
    reviews = Review.query.filter_by(movie_id=movie.id).all()
    
    return render_template('movie_details.html',
                         movie=movie,
                         user_rating=user_rating,
                         user_review=user_review,
                         reviews=reviews)

@app.route('/movie/<int:tmdb_id>/add-to-collection', methods=['POST'])
@login_required
def add_to_collection(tmdb_id):
    """Add movie to user's collection"""
    tmdb = TMDBClient()
    details = tmdb.get_movie_details(tmdb_id)
    
    if not details:
        return jsonify({'error': 'Movie not found'}), 404
    
    # Check if movie exists in database
    movie = Movie.query.filter_by(tmdb_id=tmdb_id).first()
    
    if not movie:
        # Add new movie
        movie = Movie(
            tmdb_id=tmdb_id,
            title=details['title'],
            overview=details['overview'],
            poster_path=details['poster_path'],
            release_date=details['release_date'],
            vote_average=details['vote_average'],
            genres=json.dumps(details['genres'])
        )
        db.session.add(movie)
        db.session.commit()
    
    # Check if user already rated this movie
    existing_rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
    if existing_rating:
        return jsonify({'error': 'Already rated this movie'}), 400
    
    flash(f'{movie.title} added to your collection!', 'success')
    return redirect(url_for('movie_details', tmdb_id=tmdb_id))

@app.route('/movie/<int:movie_id>/rate', methods=['POST'])
@login_required
def rate_movie(movie_id):
    """Rate a movie"""
    movie = Movie.query.get_or_404(movie_id)
    
    score = request.form.get('score', type=int)
    
    if not score or score < 1 or score > 10:
        flash('Invalid rating score.', 'error')
        return redirect(url_for('movie_details', movie_id=movie_id))
    
    # Check if already rated
    rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
    
    if rating:
        rating.score = score
        message = 'Rating updated!'
    else:
        rating = Rating(user_id=current_user.id, movie_id=movie.id, score=score)
        message = 'Movie rated successfully!'
    
    db.session.add(rating)
    db.session.commit()
    
    flash(message, 'success')
    return redirect(url_for('movie_details', movie_id=movie_id))

@app.route('/movie/<int:movie_id>/review', methods=['POST'])
@login_required
def review_movie(movie_id):
    """Add or update review for a movie"""
    movie = Movie.query.get_or_404(movie_id)
    
    title = request.form.get('title', '').strip()
    content = request.form.get('content', '').strip()
    
    if not title or not content:
        flash('Review title and content are required.', 'error')
        return redirect(url_for('movie_details', movie_id=movie_id))
    
    # Check for existing review
    review = Review.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
    
    if review:
        review.title = title
        review.content = content
        message = 'Review updated!'
    else:
        review = Review(
            user_id=current_user.id,
            movie_id=movie.id,
            title=title,
            content=content
        )
        message = 'Review added successfully!'
    
    db.session.add(review)
    db.session.commit()
    
    flash(message, 'success')
    return redirect(url_for('movie_details', movie_id=movie_id))

@app.route('/movie/<int:movie_id>/rating', methods=['DELETE'])
@login_required
def delete_rating(movie_id):
    """Delete a rating"""
    rating = Rating.query.filter_by(user_id=current_user.id, movie_id=movie_id).first_or_404()
    db.session.delete(rating)
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/movie/<int:movie_id>/review', methods=['DELETE'])
@login_required
def delete_review(movie_id):
    """Delete a review"""
    review = Review.query.filter_by(user_id=current_user.id, movie_id=movie_id).first_or_404()
    db.session.delete(review)
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    ratings = Rating.query.filter_by(user_id=current_user.id).paginate(page=page, per_page=per_page)
    stats = RecommendationEngine.get_user_stats(current_user.id)
    
    return render_template('profile.html', 
                         ratings=ratings,
                         stats=stats)

@app.route('/genres')
def genres():
    """Browse movies by genre"""
    tmdb = TMDBClient()
    genre_dict = tmdb.get_genres()
    
    return render_template('genres.html', genres=genre_dict)

@app.route('/genre/<int:genre_id>')
def browse_genre(genre_id):
    """Browse movies of a specific genre"""
    page = request.args.get('page', 1, type=int)
    
    tmdb = TMDBClient()
    result = tmdb.get_movie_by_genre(genre_id, page)
    
    if not result:
        flash('Unable to load movies. Please try again.', 'error')
        return redirect(url_for('genres'))
    
    movies = result['results']
    total_pages = result['total_pages']
    genres = tmdb.get_genres()
    genre_name = genres.get(genre_id, 'Unknown')
    
    return render_template('genre_movies.html',
                         movies=movies,
                         genre_id=genre_id,
                         genre_name=genre_name,
                         current_page=page,
                         total_pages=total_pages)

@app.route('/recommendations')
@login_required
def recommendations():
    """Personalized recommendations page"""
    recs = RecommendationEngine.get_recommendations_for_user(current_user.id, limit=50)
    stats = RecommendationEngine.get_user_stats(current_user.id)
    
    return render_template('recommendations.html',
                         recommendations=recs,
                         stats=stats)

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
