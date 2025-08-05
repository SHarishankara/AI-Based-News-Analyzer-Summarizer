from flask import Flask, request, jsonify
from newspaper import Article
from textblob import TextBlob
import nltk
nltk.download('punkt')

app = Flask(__name__)

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json()
    url = data.get('url')
    try:
        article = Article(url)
        article.download()
        article.parse()
        article.nlp()
        sentiment = TextBlob(article.text).sentiment.polarity
        sentiment_label = "positive" if sentiment > 0 else "negative" if sentiment < 0 else "neutral"
        return jsonify({
            "title": article.title,
            "authors": article.authors,
            "publish_date": str(article.publish_date),
            "summary": article.summary,
            "sentiment": sentiment_label
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)