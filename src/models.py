from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    String, Boolean, Integer, Text, ForeignKey, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

# USER
class User(db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str | None] = mapped_column(String(50))
    firstname: Mapped[str | None] = mapped_column(String(50))
    lastname: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False, default=True)

    # Relaciones
    posts: Mapped[list["Post"]] = relationship(
        back_populates="author", cascade="all, delete-orphan"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="author", cascade="all, delete-orphan"
    )

    # followers/following 
    followers: Mapped[list["Follower"]] = relationship(
        foreign_keys="Follower.user_to_id",
        back_populates="followed",
        cascade="all, delete-orphan",
    )
    following: Mapped[list["Follower"]] = relationship(
        foreign_keys="Follower.user_from_id",
        back_populates="follower",
        cascade="all, delete-orphan",
    )

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "firstname": self.firstname,
            "lastname": self.lastname,
        }


# POST
class Post(db.Model):
    __tablename__ = "post"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)

    author: Mapped[User] = relationship(back_populates="posts")
    media_items: Mapped[list["Media"]] = relationship(
        back_populates="post", cascade="all, delete-orphan"
    )
    comments: Mapped[list["Comment"]] = relationship(
        back_populates="post", cascade="all, delete-orphan"
    )


# MEDIA
class Media(db.Model):
    __tablename__ = "media"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(10), nullable=False) 
    url: Mapped[str] = mapped_column(String(400), nullable=False)
    post_id: Mapped[int] = mapped_column(ForeignKey("post.id"), nullable=False, index=True)

    post: Mapped[Post] = relationship(back_populates="media_items")


# COMMENT
class Comment(db.Model):
    __tablename__ = "comment"

    id: Mapped[int] = mapped_column(primary_key=True)
    comment_text: Mapped[str] = mapped_column(Text, nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("post.id"), nullable=False, index=True)

    author: Mapped[User] = relationship(back_populates="comments")
    post: Mapped[Post] = relationship(back_populates="comments")


# FOLLOWER 
class Follower(db.Model):
    """
    Representa la relación de seguimiento entre usuarios:
    user_from_id -> sigue a -> user_to_id
    """
    __tablename__ = "follower"
    __table_args__ = (
        UniqueConstraint("user_from_id", "user_to_id", name="uq_follow_once"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_from_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    user_to_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)

    follower: Mapped[User] = relationship(
        foreign_keys=[user_from_id], back_populates="following"
    )
    followed: Mapped[User] = relationship(
        foreign_keys=[user_to_id], back_populates="followers"
    )