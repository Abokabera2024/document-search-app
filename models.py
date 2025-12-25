"""
Document Search App - Database Models

Author: Dr. Zakaria Abokabera
Copyright (c) 2025 Dr. Zakaria Abokabera
License: MIT License

نماذج قاعدة البيانات لتطبيق البحث في المستندات
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Document(db.Model):
    """نموذج المستند"""
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)
    file_size = db.Column(db.Integer)
    file_path = db.Column(db.String(500), nullable=False)
    index_name = db.Column(db.String(255), unique=True, nullable=False)
    index_path = db.Column(db.String(500))
    chunks_count = db.Column(db.Integer, default=0)
    using_leann = db.Column(db.Boolean, default=False)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)
    access_count = db.Column(db.Integer, default=0)
    
    # العلاقات
    searches = db.relationship('SearchHistory', backref='document', lazy=True, cascade='all, delete-orphan')
    chats = db.relationship('ChatHistory', backref='document', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """تحويل إلى قاموس"""
        return {
            'id': self.id,
            'filename': self.original_filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'index_name': self.index_name,
            'chunks_count': self.chunks_count,
            'using_leann': self.using_leann,
            'upload_time': self.upload_time.isoformat() if self.upload_time else None,
            'last_accessed': self.last_accessed.isoformat() if self.last_accessed else None,
            'access_count': self.access_count
        }

class SearchHistory(db.Model):
    """سجل عمليات البحث"""
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    query = db.Column(db.Text, nullable=False)
    results_count = db.Column(db.Integer, default=0)
    search_time = db.Column(db.DateTime, default=datetime.utcnow)
    response_time = db.Column(db.Float)  # بالثواني
    search_method = db.Column(db.String(50))  # LEANN أو بحث بسيط
    
    def to_dict(self):
        """تحويل إلى قاموس"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'query': self.query,
            'results_count': self.results_count,
            'search_time': self.search_time.isoformat() if self.search_time else None,
            'response_time': self.response_time,
            'search_method': self.search_method
        }

class ChatHistory(db.Model):
    """سجل المحادثات"""
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    session_id = db.Column(db.String(100))  # لربط المحادثات في نفس الجلسة
    user_message = db.Column(db.Text, nullable=False)
    ai_response = db.Column(db.Text)
    sources_count = db.Column(db.Integer, default=0)
    chat_time = db.Column(db.DateTime, default=datetime.utcnow)
    response_time = db.Column(db.Float)  # بالثواني
    
    def to_dict(self):
        """تحويل إلى قاموس"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'session_id': self.session_id,
            'user_message': self.user_message,
            'ai_response': self.ai_response,
            'sources_count': self.sources_count,
            'chat_time': self.chat_time.isoformat() if self.chat_time else None,
            'response_time': self.response_time
        }

class ExportHistory(db.Model):
    """سجل عمليات التصدير"""
    __tablename__ = 'export_history'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=True)
    export_type = db.Column(db.String(20))  # PDF, Excel, JSON
    file_path = db.Column(db.String(500))
    export_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """تحويل إلى قاموس"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'export_type': self.export_type,
            'export_time': self.export_time.isoformat() if self.export_time else None
        }
