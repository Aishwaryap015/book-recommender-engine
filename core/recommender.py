import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import Book

class BookRecommender:
    def __init__(self):
        self.books_df = None
        self.similarity_matrix = None

    def load_data(self):
        # 1. Pull the 10,000 books from your Django Database
        data = Book.objects.all().values('id', 'title', 'author', 'year')
        self.books_df = pd.DataFrame(list(data))
        
        # 2. Create a "Soup" of data (Combining title and author for better matching)
        self.books_df['content'] = self.books_df['title'] + ' ' + self.books_df['author']

    def train(self):
        # 3. Initialize the Vectorizer
        tfidf = TfidfVectorizer(stop_words='english')
        
        # 4. Transform the book content into a math matrix
        tfidf_matrix = tfidf.fit_transform(self.books_df['content'])
        
        # 5. Calculate how similar every book is to every other book
        self.similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    def get_recommendations(self, book_title, num_books=5):
        # Find the book in our dataframe
        try:
            idx = self.books_df[self.books_df['title'] == book_title].index[0]
            # Get similarity scores for all books compared to this one
            sim_scores = list(enumerate(self.similarity_matrix[idx]))
            # Sort them from highest to lowest
            sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
            # Get the top N results (skipping the first one because it's the book itself)
            book_indices = [i[0] for i in sim_scores[1:num_books+1]]
            return self.books_df.iloc[book_indices]['title'].tolist()
        except IndexError:
            return ["Book not found in database"]