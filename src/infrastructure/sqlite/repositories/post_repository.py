# src/infrastructure/sqlite/repositories/post_repository.py
from typing import List, Optional
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from src.infrastructure.sqlite.models.posts import Post
from src.core.exceptions import DatabaseError, AlreadyExistsError, NotFoundError
from .base import BaseRepository


class PostRepository(BaseRepository):
    def get_all(self) -> List[Post]:
        try:
            return self.session.query(Post).all()
        except SQLAlchemyError as e:
            raise DatabaseError(f"Ошибка получения постов: {str(e)}")

    def get_by_id(self, post_id: int) -> Optional[Post]:
        try:
            post = self.session.query(Post).filter(Post.id == post_id).first()
            return post
        except SQLAlchemyError as e:
            raise DatabaseError(f"Ошибка получения поста ID {post_id}: {str(e)}")

    def create(self, data: dict) -> Post:
        try:
            post = Post(**data)
            self.session.add(post)
            self.session.commit()
            self.session.refresh(post)
            return post
        except IntegrityError as e:
            self.session.rollback()
            raise AlreadyExistsError("Пост", "title", data.get("title", "unknown"))
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Ошибка создания поста: {str(e)}")

    def update(self, post_id: int, data: dict) -> Optional[Post]:
        try:
            post = self.get_by_id(post_id)
            if not post:
                return None
            for key, value in data.items():
                if value is not None:
                    setattr(post, key, value)
            self.session.commit()
            self.session.refresh(post)
            return post
        except IntegrityError as e:
            self.session.rollback()
            raise AlreadyExistsError("Пост", "title", data.get("title", "unknown"))
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Ошибка обновления поста: {str(e)}")

    def delete(self, post_id: int) -> bool:
        try:
            post = self.get_by_id(post_id)
            if not post:
                return False
            self.session.delete(post)
            self.session.commit()
            return True
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Ошибка удаления поста: {str(e)}")