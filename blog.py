from psycopg.rows import dict_row
from db import get_connection

class Blog:

    def __init__(blg, id=None, title=None, content=None, created_at=None, updated_at=None ):
        blg.id = id
        blg.title = title
        blg.content = content
        blg.created_at = created_at
        blg.updated_at = updated_at

    @staticmethod
    def from_row(row: dict):

        if row is None:
            return None
        
        return Blog(
            id = row.get("id"),
            title = row.get("title"),
            content = row.get("content"),
            created_at = row.get("created_at"),
            updated_at = row.get("updated_at"),
        )
    
    def to_dict(blg):

        return{
            "id" : blg.id,
            "title" : blg.title,
            "content" : blg.content,
            "created_at" : blg.created_at.isoformat() if blg.created_at else None,
            "updated_at" : blg.updated_at.isoformat() if blg.updated_at else None,     
        }
    
    @staticmethod
    def get_all():

        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    SELECT id, title, content, created_at, updated_at
                    FROM blogs
                    ORDER BY created_at DESC
                    """
                )
                rows = cur.fetchall()

        blogs = list(map(lambda row: Blog.from_row(row), rows))

        blogs = list(filter(lambda b: b.content is not None and b.content.strip() != "", blogs))

        for blog in blogs:
            if not isinstance(blog, Blog):
                raise TypeError("Expected Blog instance")

        return blogs

    @staticmethod
    def get_by_id(blog_id: int):

        with get_connection() as conn:
            with conn.cursor(row_factory = dict_row) as cur:
                cur.execute(
                    """
                    SELECT id, title, content, created_at, updated_at
                    FROM blogs
                    WHERE id = %s
                    """,
                    (blog_id,),
                )
                row = cur.fetchone()

        if not row:
            return None
        
        return Blog.from_row(row)
    
    def save(blg):
        if not blg.title or not blg.content:
            raise ValueError("Title and content are required to save a blog")
        
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    INSERT INTO blogs (title, content)
                    VALUES (%s, %s)
                    RETURNING id, title, content, created_at, updated_at
                    """,
                    (blg.title, blg.content),
                )
                row = cur.fetchone()

        created = Blog.from_row(row)
        blg.id = created.id
        blg.title = created.title
        blg.content = created.content
        blg.created_at = created.created_at
        blg.updated_at = created.updated_at

        return blg
    
    def update(blg):

        if blg.id is None:
            raise ValueError("Cannot update a blog without an ID")
        
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    """
                    UPDATE blogs
                    SET title = %s, content = %s, updated_at = NOW()
                    WHERE id = %s
                    RETURNING id, title, content, created_at, updated_at
                    """,
                    (blg.title, blg.content, blg.id),
                )
                row = cur.fetchone()

        if not row:
            return None

        updated = Blog.from_row(row)
        blg.title = updated.title
        blg.content = updated.content
        blg.created_at = updated.created_at
        blg.updated_at = updated.updated_at

        return blg

    def delete(blg):

        if blg.id is None:
            raise ValueError("Cannot delete a blog without an ID")

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM blogs WHERE id = %s",
                    (blg.id,),
                )
        
        return True
    
    def translate(blg, source_lang: str, target_lang: str):
    
        try:
            from translate import Translator
            
            translator = Translator(from_lang=source_lang, to_lang=target_lang)
            translated_text = translator.translate(blg.content)
            return translated_text

        except Exception as e:
            raise RuntimeError(f"Translation failed: {str(e)}")

    def text_to_speech(blg, text: str, filename: str, lang: str):
    
        try:
            from gtts import gTTS
            import os
            import platform
            from pathlib import Path

            audio_folder = Path("audio")
            audio_folder.mkdir(exist_ok=True)

            file_path = audio_folder / filename

            tts = gTTS(text, lang = lang)
            tts.save(str(file_path))

            system = platform.system()

            if system == "Darwin":        
                os.system(f"afplay {file_path}")
            elif system == "Linux":       
                os.system(f"mpg123 {file_path}")
            elif system == "Windows":     
                os.system(f"start {file_path}")

            return str(file_path)

        except Exception as e:
            raise RuntimeError(f"TTS generation failed: {str(e)}")

