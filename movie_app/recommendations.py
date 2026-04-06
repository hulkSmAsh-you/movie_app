from models import Movie, Rating, Review, User
from sqlalchemy import func
import json

class RecommendationEngine:
    """Movie recommendation engine based on ratings and genres"""
    
    @staticmethod
    def get_recommendations_for_user(user_id, limit=10):
        """
        Get movie recommendations for a user based on:
        1. Movies rated highly by similar users (collaborative filtering)
        2. Movies in genres the user likes (content-based filtering)
        """
        user = User.query.get(user_id)
        if not user:
            return []
        
        recommendations = []
        
        # Get user's rated movies and genres they liked
        user_ratings = Rating.query.filter_by(user_id=user_id).all()
        
        if not user_ratings:
            # If no ratings, return popular movies
            return RecommendationEngine._get_popular_movies(limit)
        
        # Extract movies user liked (rating >= 7)
        liked_movie_ids = set()
        liked_genres = set()
        
        for rating in user_ratings:
            if rating.score >= 7:
                liked_movie_ids.add(rating.movie_id)
                movie = rating.movie
                if movie.genre:
                    genres = [g.strip() for g in movie.genre.split(',')]
                    liked_genres.update(genres)
        
        # Get all rated movies to exclude from recommendations
        rated_movie_ids = {r.movie_id for r in user_ratings}
        
        # 1. Find similar users (users who liked movies this user liked)
        similar_users = RecommendationEngine._find_similar_users(user_id, liked_movie_ids, limit=5)
        
        # 2. Get movies rated highly by similar users
        collaborative_recommendations = RecommendationEngine._get_collaborative_recommendations(
            similar_users, rated_movie_ids, limit
        )
        recommendations.extend(collaborative_recommendations)
        
        # 3. Get movies in genres user likes
        content_recommendations = RecommendationEngine._get_content_based_recommendations(
            liked_genres, rated_movie_ids, limit
        )
        recommendations.extend(content_recommendations)
        
        # Remove duplicates and sort by score
        unique_recs = {}
        for rec in recommendations:
            movie_id = rec['id']
            if movie_id not in unique_recs:
                unique_recs[movie_id] = rec
            else:
                unique_recs[movie_id]['score'] += rec['score']
        
        sorted_recs = sorted(unique_recs.values(), key=lambda x: x['score'], reverse=True)
        
        return sorted_recs[:limit]
    
    @staticmethod
    def _find_similar_users(user_id, liked_movie_ids, limit=5):
        """Find users with similar taste"""
        if not liked_movie_ids:
            return []
        
        # Find users who also rated movies this user liked highly
        similar_users = (
            User.query.join(Rating)
            .filter(
                Rating.movie_id.in_(liked_movie_ids),
                Rating.score >= 7,
                User.id != user_id
            )
            .group_by(User.id)
            .order_by(func.count(Rating.id).desc())
            .limit(limit)
            .all()
        )
        
        return similar_users
    
    @staticmethod
    def _get_collaborative_recommendations(similar_users, exclude_movie_ids, limit):
        """Get recommendations from similar users' ratings"""
        recommendations = []
        
        for user in similar_users:
            # Get movies this similar user rated highly but original user hasn't seen
            other_ratings = (
                Rating.query.filter(
                    Rating.user_id == user.id,
                    Rating.score >= 7,
                    ~Rating.movie_id.in_(exclude_movie_ids)
                )
                .all()
            )
            
            for rating in other_ratings:
                movie = rating.movie
                recommendations.append({
                    'id': movie.id,
                    'title': movie.title,
                    'description': movie.description,
                    'genre': movie.genre,
                    'release_year': movie.release_year,
                    'reason': 'Similar users liked this',
                    'score': rating.score
                })
        
        return recommendations
    
    @staticmethod
    def _get_content_based_recommendations(liked_genres, exclude_movie_ids, limit):
        """Get recommendations based on genres user likes"""
        recommendations = []
        
        if not liked_genres:
            return recommendations
        
        # Find movies in genres user likes
        movies = Movie.query.filter(
            ~Movie.id.in_(exclude_movie_ids)
        ).all()
        
        for movie in movies:
            if movie.genre:
                movie_genres = [g.strip() for g in movie.genre.split(',')]
                # Check overlap with user's liked genres
                overlap = len(set(movie_genres) & liked_genres)
                if overlap > 0:
                    recommendations.append({
                        'id': movie.id,
                        'title': movie.title,
                        'description': movie.description,
                        'genre': movie.genre,
                        'release_year': movie.release_year,
                        'reason': f'Similar to movies you liked',
                        'score': overlap  # Use overlap as score
                    })
        
        return recommendations
    
    @staticmethod
    def _get_popular_movies(limit):
        """Return popular movies when no user data available"""
        # Get movies with most ratings
        movies = (
            Movie.query
            .outerjoin(Rating)
            .group_by(Movie.id)
            .order_by(func.count(Rating.id).desc())
            .limit(limit)
            .all()
        )
        
        return [
            {
                'id': m.id,
                'title': m.title,
                'description': m.description,
                'genre': m.genre,
                'release_year': m.release_year,
                'reason': 'Popular movies',
                'score': len(m.ratings)  # Number of ratings as score
            }
            for m in movies
        ]
    
    @staticmethod
    def get_user_stats(user_id):
        """Get user's rating statistics"""
        ratings = Rating.query.filter_by(user_id=user_id).all()
        
        if not ratings:
            return {
                'total_movies': 0,
                'average_rating': 0,
                'highest_rating': 0,
                'lowest_rating': 0
            }
        
        scores = [r.score for r in ratings]
        
        return {
            'total_movies': len(ratings),
            'average_rating': sum(scores) / len(scores),
            'highest_rating': max(scores),
            'lowest_rating': min(scores)
        }
