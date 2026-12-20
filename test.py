from app import app, db

with app.app_context():
    db.drop_all()
    db.create_all()
    print("properly reset")

    with app.test_client() as client:
        res = client.post('/signup', json={
            "fname": "John",
            "lname": "Doe",
            "email": "improveme@gmail.com",
            "password": "pass12345"
        })
        print('signup', res.status_code, res.get_json())

        res = client.post('/login', json={
            "email": "improveme@gmail.com",
            "password": "pass12345"
        })
        print('login', res.status_code, res.get_json())