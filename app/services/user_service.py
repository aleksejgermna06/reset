from typing import Any, Dict, Optional, Tuple

from app.models.diagnostic_request import DiagnosticRequest
from app.models.enums import UserRole, ResponseStatus, RequestStatus, TransactionType, TransactionStatus
from app.models.expert_response import ExpertResponse
from app.models.user import Profile, User
from app.repositories.user_repository import UserRepository
from app import db
from app.utils.auth import generate_user_tokens


class UserService:

    def __init__(self, users: Optional[UserRepository] = None):
        self._users = users or UserRepository()

    def register(
        self,
        email: str,
        username: str,
        password: str,
        role: UserRole = UserRole.CLIENT,
    ) -> Tuple[User, Dict[str, Any]]:
        if self._users.find_by_email(email):
            raise ValueError("EMAIL_EXISTS")

        if self._users.find_by_username(username):
            raise ValueError("USERNAME_EXISTS")

        try:
            user = User(email=email, username=username, role=role)
            user.set_password(password)
            self._users.add(user)
            self._users.flush()
            profile = Profile(user_id=user.id)
            self._users.add_profile(profile)
            self._users.commit()
        except ValueError:
            self._users.rollback()
            raise

        payload = {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "role": user.role.value if isinstance(user.role, UserRole) else user.role,
            "is_verified": user.is_verified,
            "created_at": user.created_at.isoformat(),
        }
        return user, payload

    def authenticate_user(self, login, password):
        if not login or not password:
            raise ValueError("LOGIN_PASSWORD_REQUIRED")

        user = User.query.filter(
            (User.email == login) | (User.username == login)
        ).first()

        if not user or not user.check_password(password):
            raise ValueError("INVALID_CREDENTIALS")

        tokens = generate_user_tokens(user)

        user.set_refresh_token(tokens['refresh_token'])
        db.session.commit()

        return {
            **tokens,
            'user': {
                'id': user.id,
                'email': user.email,
                'username': user.username,
                'role': user.role,
                'is_verified': user.is_verified
            }
        }

    def logout_user(self, user_id: int):
        user = User.query.get(user_id)
        if user:
            user.clear_refresh_token()
            db.session.commit()
        return True

    @staticmethod
    def get_expert_stats(user):
        if user.role != UserRole.EXPERT:
            return None

        user_ratings = getattr(user, 'ratings_received', [])
        ratings = [r.rating for r in user_ratings]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        user_txs = getattr(user, 'transactions', [])

        balance = 0
        for t in user_txs:
            if t.status == TransactionStatus.COMPLETED:
                amount = float(t.amount)
                if t.type == TransactionType.INCOME:
                    balance += amount
                else:
                    balance -= amount

        return {
            "avg_rating": round(avg_rating, 1),
            "reviews_count": len(ratings),
            "balance": round(balance, 2)
        }

    def update_user_profile(self, user_id: int, data: dict):
        user = User.query.get(user_id)
        if not user or not user.profile:
            raise ValueError("PROFILE_NOT_FOUND")

        allowed_fields = ['full_name', 'phone', 'avatar', 'bio']
        for field in allowed_fields:
            if field in data:
                setattr(user.profile, field, data[field])

        db.session.commit()
        return user.profile

    @staticmethod
    def create_response(request_id, expert, cover_letter, price):
        existing = ExpertResponse.query.filter_by(request_id=request_id, expert_id=expert.id).first()
        if existing:
            raise ValueError("RESPONSE_ALREADY_SENT")

        new_response = ExpertResponse(
            request_id=request_id,
            expert_id=expert.id,
            cover_letter=cover_letter,
            price=price
        )
        db.session.add(new_response)
        db.session.commit()
        return new_response

    @staticmethod
    def accept_expert(request_id, response_id, user_id):
        request = DiagnosticRequest.query.get(request_id)
        if not request or request.client_id != user_id:
            raise ValueError("ACCESS_DENIED")

        target_response = ExpertResponse.query.get(response_id)
        if not target_response or target_response.request_id != int(request_id):
            raise ValueError("RESPONSE_NOT_FOUND")

        target_response.status = ResponseStatus.ACCEPTED

        for resp in request.responses:
            if resp.id != target_response.id:
                resp.status = ResponseStatus.DECLINED

        request.status = RequestStatus.IN_PROGRESS

        db.session.commit()
        return target_response