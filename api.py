from flask import Flask, jsonify, request
from blog import Blog

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Blog API is running"}), 200

def error_response(message, status=400):
    return jsonify({"error": message}), status

@app.route("/blogs", methods=["POST"])
def create_blog():
    data = request.get_json(silent = True) or {}

    title = data.get("title")
    content = data.get("content")

    if not title or not content:
        return error_response("Both 'title' and 'content' are required")

    try:
        blog = Blog(title = title, content = content)
        blog.save()
        return jsonify(blog.to_dict()), 201
    except Exception as e:
        return error_response(f"Failed to create blog: {str(e)}", 500)

@app.route("/blogs", methods=["GET"])
def get_blogs():
    try:
        blogs = Blog.get_all()
        blogs_json = list(map(lambda b: b.to_dict(), blogs))

        return jsonify(blogs_json), 200
    
    except Exception as e:
        return error_response(f"Failed to fetch blogs: {str(e)}", 500)
    
@app.route("/blogs/<int:blog_id>", methods=["GET"])
def get_blog_by_id(blog_id):
    try:
        blog = Blog.get_by_id(blog_id)

        if not blog:
            return error_response("Blog not found", 404)

        return jsonify(blog.to_dict()), 200

    except Exception as e:
        return error_response(f"Failed to fetch blog: {str(e)}", 500)

@app.route("/blogs/<int:blog_id>", methods=["PUT"])
def update_blog(blog_id):
    data = request.get_json(silent=True) or {}

    try:
        blog = Blog.get_by_id(blog_id)

        if not blog:
            return error_response("Blog not found", 404)

        if "title" in data:
            blog.title = data["title"]
        if "content" in data:
            blog.content = data["content"]

        updated = blog.update()

        return jsonify(updated.to_dict()), 200

    except Exception as e:
        return error_response(f"Failed to update blog: {str(e)}", 500)

@app.route("/blogs/<int:blog_id>", methods=["DELETE"])
def delete_blog(blog_id):
    try:
        blog = Blog.get_by_id(blog_id)

        if not blog:
            return error_response("Blog not found", 404)

        blog.delete()

        return jsonify({"message": "Blog deleted successfully"}), 200

    except Exception as e:
        return error_response(f"Failed to delete blog: {str(e)}", 500)

@app.route("/blogs/<int:blog_id>/translate", methods=["GET"])
def translate_blog(blog_id):
    source = request.args.get("source", None)
    target = request.args.get("target", None)

    if not source or not target:
        return error_response("Query params 'source' and 'target' are required", 400)

    try:
        blog = Blog.get_by_id(blog_id)
        if not blog:
            return error_response("Blog not found", 404)

        translated = blog.translate(source, target)

        return jsonify({
            "id": blog.id,
            "original_title": blog.title,
            "original_content": blog.content,
            "translated_content": translated
        }), 200

    except Exception as e:
        return error_response(f"Translation error: {str(e)}", 500)

@app.route("/blogs/<int:blog_id>/tts", methods=["GET"])
def tts_blog(blog_id):
    source = request.args.get("source")
    target = request.args.get("target")

    if not source or not target:
        return error_response("Query params 'source' and 'target' are required")

    try:
        blog = Blog.get_by_id(blog_id)
        if not blog:
            return error_response("Blog not found", 404)

        translated_text = blog.translate(source, target)

        filename = f"blog_{blog.id}_audio.mp3"

        file_path = blog.text_to_speech(translated_text, filename, lang=target)

        return jsonify({
            "id": blog.id,
            "audio_file": file_path,
            "message": "Audio generated successfully"
        }), 200

    except Exception as e:
        return error_response(f"TTS error: {str(e)}", 500)


if __name__ == "__main__":
    app.run(debug=True)