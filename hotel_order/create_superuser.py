import getpass
import bcrypt
from database import sessionLocal
from models import Users


def main():
    name = input('Name: ')
    username = input('Username: ')
    email = input('Email: ')
    password = getpass.getpass('Password: ')
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    db = sessionLocal()
    try:
        user = Users(
            name=name,
            username=username,
            email=email,
            password=hashed,
            is_superuser=True,
        )
        db.add(user)
        db.commit()
        print('Superuser created')
    except Exception as e:
        db.rollback()
        print('Error:', e)
    finally:
        db.close()

if __name__ == '__main__':
    main()
