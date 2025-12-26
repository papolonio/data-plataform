from flask_login import UserMixin


class User(UserMixin):
    """Modelo de usuário para autenticação e RLS"""

    def __init__(self, user_id, email, name, role, team_id=None):
        self.id = user_id
        self.email = email
        self.name = name
        self.role = role  # 'Diretor', 'Gerente', 'Colaborador'
        self.team_id = team_id

    def __repr__(self):
        return f'<User {self.email} - {self.role}>'

    @staticmethod
    def get_by_id(user_id):
        """Recupera usuário por ID (mock para demonstração)"""
        users_db = User._get_mock_users()
        return users_db.get(user_id)

    @staticmethod
    def get_by_email(email):
        """Recupera usuário por email"""
        users_db = User._get_mock_users()
        for user in users_db.values():
            if user.email == email:
                return user
        return None

    @staticmethod
    def verify_password(email, password):
        """Verifica credenciais (mock para demonstração)"""
        # Em produção, use hash de senha (bcrypt, argon2, etc.)
        mock_passwords = {
            'diretor@empresa.com': 'diretor123',
            'gerente@empresa.com': 'gerente123',
            'vendedor@empresa.com': 'vendedor123'
        }

        user = User.get_by_email(email)
        if user and mock_passwords.get(email) == password:
            return user
        return None

    @staticmethod
    def _get_mock_users():
        """Mock de usuários para demonstração"""
        return {
            1: User(
                user_id=1,
                email='diretor@empresa.com',
                name='Carlos Silva',
                role='Diretor',
                team_id=None
            ),
            2: User(
                user_id=2,
                email='gerente@empresa.com',
                name='Ana Santos',
                role='Gerente',
                team_id='Team A'
            ),
            3: User(
                user_id=3,
                email='vendedor@empresa.com',
                name='João Oliveira',
                role='Colaborador',
                team_id='Team A'
            )
        }
