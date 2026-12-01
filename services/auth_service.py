
class AuthService:
    VALID_USERNAME = "student"
    VALID_PASSWORD = "desingp"
    TOKEN = "abcd12345"

    def authenticate(self, username, password):
        if (
            username == self.VALID_USERNAME
            and password == self.VALID_PASSWORD
        ):
            return self.TOKEN

        return None

    def is_valid_token(self, token):
        return token == self.TOKEN
