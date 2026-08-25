from auth_app.database.models import UserProfile, RefreshToken
from sqladmin import ModelView



class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = [UserProfile.first_name, UserProfile.last_name]

class RefreshTokenAdmin(ModelView, model=RefreshToken):
    column_list = [RefreshToken.token_user]
