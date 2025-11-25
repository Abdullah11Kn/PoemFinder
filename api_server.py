#!/usr/bin/env python3
"""
Flask API Server for PoemFinder
Exposes the hybrid search engine through REST API endpoints
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from typing import Dict, List
import traceback

from main import EnhancedPoemFinder
from feedback_manager import FeedbackManager

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize the PoemFinder once at startup
print("Initializing PoemFinder...")
finder = EnhancedPoemFinder(use_semantic=True)
print("PoemFinder ready!")

# Initialize Feedback Manager
print("Initializing FeedbackManager...")
feedback_mgr = FeedbackManager(db_path="feedback.db")
print("FeedbackManager ready!")


# Era translations
ERA_TRANSLATIONS = {
    'Pre_Islam': 'العصر الجاهلي',
    'Islamic': 'صدر الإسلام',
    'Umayyad': 'العصر الأموي',
    'Abbasid': 'العصر العباسي',
    'Fatimid': 'العصر الفاطمي',
    'Ayyubid': 'العصر الأيوبي',
    'Mamluk': 'العصر المملوكي',
    'Ottoman': 'العصر العثماني',
    'Modern': 'العصر الحديث',
    'Andalusian': 'العصر الأندلسي',
    'Seasoned': 'المخضرمين',
    'Dual_eras': 'بين عصرين',
    'Unspecified': 'غير محدد'
}

def format_poem_for_ui(poem: Dict) -> Dict:
    """
    Transform poem from internal format to UI-compatible format.
    
    Internal format has:
    - poet, era, first_hemistich, second_hemistich, poem_title, link
    
    UI expects:
    - title, poet, era, verses: [{first, second}], description
    """
    # Get the dataframe to fetch all verses for this poem
    df = finder.indexer.df
    
    title = poem.get('poem_title', 'بدون عنوان')
    poet = poem.get('poet', 'شاعر غير معروف')
    
    # Translate era
    raw_era = poem.get('era', 'Unspecified')
    era = ERA_TRANSLATIONS.get(raw_era, raw_era)
    
    link = poem.get('link')
    
    # Fetch all verses for this poem
    verses = []
    try:
        import polars as pl
        if link:
            verses_df = df.filter(pl.col("link") == link)
        elif title and poet:
            verses_df = df.filter(
                (pl.col("poem_title") == title) & 
                (pl.col("poet") == poet)
            )
        else:
            # Fallback: use just the single verse we have
            verses_df = None
        
        if verses_df is not None and not verses_df.is_empty():
            verses_data = verses_df.select(['first_hemistich', 'second_hemistich']).to_dicts()
            verses = [
                {
                    "first": v.get('first_hemistich', ''),
                    "second": v.get('second_hemistich', '')
                }
                for v in verses_data
            ]
    except Exception as e:
        print(f"Warning: Could not fetch full verses: {e}")
        # Fallback to single verse
        verses = [{
            "first": poem.get('first_hemistich', ''),
            "second": poem.get('second_hemistich', '')
        }]
    
    # Generate a simple description based on why it matched
    description = "قصيدة مطابقة لبحثك"
    
    # Add more context if we have scores
    if 'similarity_score' in poem:
        similarity = poem['similarity_score']
        if similarity > 0.8:
            description = "قصيدة مطابقة بشكل كبير للبحث (دلالي)"
        elif similarity > 0.6:
            description = "قصيدة ذات صلة جيدة بالبحث"
    
    # Extract additional metadata with Arabic prioritization
    # Prioritize Arabic columns ('البحر', 'قافية', 'type_ar')
    meter = poem.get('البحر') or poem.get('meter', 'بحر غير محدد')
    rhyme = poem.get('قافية') or poem.get('rhyme', 'قافية غير محددة')
    category = poem.get('type_ar') or poem.get('category', 'نوع غير محدد')

    return {
        "title": title,
        "poet": poet,
        "era": era,
        "meter": meter,
        "rhyme": rhyme,
        "category": category,
        "verses": verses,
        "description": description
    }


@app.route('/api/search', methods=['POST'])
def search():
    """
    Search for poems based on a query.
    
    Request body:
    {
        "query": "search query here",
        "top_k": 5 (optional)
    }
    
    Response:
    {
        "status": "success",
        "query": "user query",
        "poems": [...]
    }
    """
    try:
        data = request.get_json(silent=True)
        
        if not data or 'query' not in data:
            return jsonify({
                "status": "error",
                "message": "يرجى تقديم استعلام البحث"
            }), 400
        
        query = data['query'].strip()
        top_k = data.get('top_k', 5)
        model = data.get('model')  # Optional model parameter
        
        if not query:
            return jsonify({
                "status": "error",
                "message": "استعلام البحث فارغ"
            }), 400
        
        # Process the query through PoemFinder
        result = finder.process_query(query, top_k=top_k, use_hybrid=True, preferred_model=model)
        
        # Check if search was successful
        if result.get('status') != 'success':
            return jsonify({
                "status": "error",
                "message": result.get('message', 'لم نتمكن من العثور على قصائد')
            }), 404
        
        # Transform poems to UI format
        poems = result.get('poems', [])
        formatted_poems = [format_poem_for_ui(poem) for poem in poems]
        
        # Log the interaction
        interaction_id = feedback_mgr.log_interaction(
            query=query,
            model=model or "default",
            metadata=result.get('llm_output', {}),
            results=poems,
            raw_answer=result.get('raw_answer', '')
        )
        
        return jsonify({
            "status": "success",
            "query": query,
            "poems": formatted_poems,
            "pipeline": result.get('pipeline', 'hybrid'),
            "raw_answer": result.get('raw_answer', ''),
            "interaction_id": interaction_id  # Return ID for frontend to use
        })
    
    except Exception as e:
        print(f"Error processing search: {e}")
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": "حدث خطأ أثناء البحث. يرجى المحاولة مرة أخرى."
        }), 500


@app.route('/api/raw-answer', methods=['POST'])
def raw_answer():
    """
    Get raw LLM answer only (fast endpoint).
    
    Request:
    {
        "query": "search query here",
        "model": "model name" (optional)
    }
    
    Response:
    {
        "status": "success",
        "query": "user query",
        "raw_answer": "LLM response"
    }
    """
    try:
        data = request.get_json(silent=True)
        
        if not data or 'query' not in data:
            return jsonify({
                "status": "error",
                "message": "يرجى تقديم استعلام البحث"
            }), 400
        
        query = data['query'].strip()
        model = data.get('model')
        
        if not query:
            return jsonify({
                "status": "error",
                "message": "استعلام البحث فارغ"
            }), 400
        
        # Get raw answer only (fast)
        raw_answer = finder.parser.get_raw_answer(query, model_name=model)
        
        if not raw_answer:
            return jsonify({
                "status": "error",
                "message": "فشل النموذج في توليد إجابة. يرجى المحاولة مرة أخرى أو تغيير النموذج."
            }), 500

        return jsonify({
            "status": "success",
            "query": query,
            "raw_answer": raw_answer
        })
    
    except Exception as e:
        print(f"Error getting raw answer: {e}")
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": "حدث خطأ أثناء معالجة الطلب. يرجى المحاولة مرة أخرى."
        }), 500


@app.route('/api/feedback', methods=['POST'])
def feedback():
    """
    Receive user feedback.
    
    Request:
    {
        "interaction_id": "uuid",
        "feedback_type": "like" | "best" | "copy" | "all_bad",
        "poem_id": "optional",
        "feedback_text": "optional text for all_bad"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'interaction_id' not in data or 'feedback_type' not in data:
            return jsonify({
                "status": "error",
                "message": "Missing required fields"
            }), 400
        
        interaction_id = data['interaction_id']
        feedback_type = data['feedback_type']
        poem_id = data.get('poem_id')
        feedback_text = data.get('feedback_text')
        
        # Log the feedback
        feedback_mgr.log_feedback(
            interaction_id=interaction_id,
            feedback_type=feedback_type,
            poem_id=poem_id,
            feedback_text=feedback_text
        )
        
        return jsonify({
            "status": "success",
            "message": "Feedback received"
        })
    
    except Exception as e:
        print(f"Error processing feedback: {e}")
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": "Failed to process feedback"
        }), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "PoemFinder API"
    })


if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("🚀 Starting PoemFinder API Server")
    print("=" * 70)
    print("\nAPI Endpoints:")
    print("  POST /api/search - Search for poems")
    print("  GET  /api/health - Health check")
    print("\nServer running on: http://localhost:8000")
    print("=" * 70 + "\n")
    
    app.run(host='0.0.0.0', port=8000, debug=True)
